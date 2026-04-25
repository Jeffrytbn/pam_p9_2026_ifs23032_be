from flask import Blueprint, request, jsonify
from app.extensions import db
from app.models.quiz_model import Quiz
from app.models.question_model import Question
from app.models.request_log_model import RequestLog
from app.services.quiz_service import generate_quiz
from app.utils.jwt_helper import token_required

quiz_bp = Blueprint("quiz", __name__, url_prefix="/quizzes")

# Batasan jumlah soal (sesuai ketentuan)
TOTAL_MIN = 1
TOTAL_MAX = 10


# ─────────────────────────────────────────────────────────────────────────────
# POST /quizzes/generate   — Generate quiz baru dengan AI
# ─────────────────────────────────────────────────────────────────────────────

@quiz_bp.route("/generate", methods=["POST"])
@token_required
def generate(current_user):
    """
    Protected.
    Body: { "topic": "OOP", "difficulty": "medium", "total": 5 }
    """
    data = request.get_json()

    if not data:
        return jsonify({"message": "Request body is required"}), 400

    topic      = str(data.get("topic",      "")).strip()
    difficulty = str(data.get("difficulty", "medium")).strip().lower()
    total      = data.get("total", 5)

    # ── Validasi input ───────────────────────────────────────────────
    if not topic:
        return jsonify({"message": "Topic is required"}), 400

    if difficulty not in ("easy", "medium", "hard"):
        return jsonify({"message": "Difficulty must be: easy, medium, or hard"}), 400

    if not isinstance(total, int) or total < TOTAL_MIN:
        return jsonify({"message": f"Total questions min is {TOTAL_MIN}"}), 400

    if total > TOTAL_MAX:
        return jsonify({"message": f"Total questions max is {TOTAL_MAX}"}), 400

    # ── Generate via quiz_service (dengan retry) ─────────────────────
    try:
        questions_data = generate_quiz(
            topic=topic,
            difficulty=difficulty,
            total=total
        )
    except Exception as e:
        # Catat request log gagal
        _save_request_log(topic, difficulty, total, raw_response=str(e))
        return jsonify({"message": "Failed to generate quiz", "error": str(e)}), 500

    # ── Simpan Quiz ke database ──────────────────────────────────────
    try:
        quiz = Quiz(
            topic           = topic,
            difficulty      = difficulty,
            total_questions = len(questions_data),
            created_by      = current_user.id,
        )
        db.session.add(quiz)
        db.session.flush()   # dapatkan quiz.id sebelum commit

        saved_questions = []
        for q in questions_data:
            opts = q["options"]
            question = Question(
                quiz_id        = quiz.id,
                question_text  = q["question"],
                option_a       = opts["A"],
                option_b       = opts["B"],
                option_c       = opts["C"],
                option_d       = opts["D"],
                correct_answer = q["correct_answer"],
                explanation    = q["explanation"],
            )
            db.session.add(question)
            saved_questions.append(question)

        # Catat request log sukses
        _save_request_log(
            topic, difficulty, total,
            raw_response=f"quiz_id={quiz.id}, questions={len(saved_questions)}"
        )

        db.session.commit()

    except Exception as e:
        db.session.rollback()
        return jsonify({"message": "Failed to save quiz to database", "error": str(e)}), 500

    # ── Response sesuai modul ────────────────────────────────────────
    return jsonify({
        "quiz_id":         quiz.id,
        "topic":           quiz.topic,
        "difficulty":      quiz.difficulty,
        "total_questions": quiz.total_questions,
        "questions":       [q.to_response_dict() for q in saved_questions],
    }), 200


# ─────────────────────────────────────────────────────────────────────────────
# GET /quizzes?page=1&per_page=10   — Daftar quiz dengan pagination
# ─────────────────────────────────────────────────────────────────────────────

@quiz_bp.route("", methods=["GET"])
@token_required
def get_all(current_user):
    """
    Protected.
    Query params: page (default 1), per_page (default 10)
    """
    page     = request.args.get("page",     default=1,  type=int)
    per_page = request.args.get("per_page", default=10, type=int)

    # Clamp nilai
    page     = max(1, page)
    per_page = max(1, min(100, per_page))

    query = Quiz.query.order_by(Quiz.id.desc())
    total = query.count()

    quizzes = (
        query
        .offset((page - 1) * per_page)
        .limit(per_page)
        .all()
    )

    return jsonify({
        "data":        [q.to_dict() for q in quizzes],
        "page":        page,
        "per_page":    per_page,
        "total":       total,
        "total_pages": max(1, (total + per_page - 1) // per_page),
    }), 200


# ─────────────────────────────────────────────────────────────────────────────
# GET /quizzes/<quiz_id>   — Detail quiz beserta semua soal
# ─────────────────────────────────────────────────────────────────────────────

@quiz_bp.route("/<int:quiz_id>", methods=["GET"])
@token_required
def get_detail(current_user, quiz_id):
    """Protected."""
    quiz = Quiz.query.get(quiz_id)

    if not quiz:
        return jsonify({"message": f"Quiz with id {quiz_id} not found"}), 404

    return jsonify(quiz.to_dict_detail()), 200


# ─────────────────────────────────────────────────────────────────────────────
# POST /quizzes/<quiz_id>/submit   — Submit jawaban & hitung skor
# ─────────────────────────────────────────────────────────────────────────────

@quiz_bp.route("/<int:quiz_id>/submit", methods=["POST"])
@token_required
def submit(current_user, quiz_id):
    """
    Protected.
    Body: { "answers": [{"question_id": 1, "answer": "B"}, ...] }
    """
    quiz = Quiz.query.get(quiz_id)
    if not quiz:
        return jsonify({"message": f"Quiz with id {quiz_id} not found"}), 404

    data = request.get_json()
    if not data or "answers" not in data:
        return jsonify({"message": "Field 'answers' is required"}), 400

    answers = data["answers"]
    if not isinstance(answers, list) or not answers:
        return jsonify({"message": "Answers must be a non-empty list"}), 400

    # Map question_id → Question
    questions_map = {q.id: q for q in quiz.questions}

    results       = []
    correct_count = 0

    for item in answers:
        q_id        = item.get("question_id")
        user_answer = str(item.get("answer", "")).strip().upper()
        question    = questions_map.get(q_id)

        if not question:
            continue   # skip soal yang bukan milik quiz ini

        is_correct = user_answer == question.correct_answer
        if is_correct:
            correct_count += 1

        results.append({
            "question_id":    q_id,
            "your_answer":    user_answer,
            "correct_answer": question.correct_answer,
            "is_correct":     is_correct,
            "explanation":    question.explanation,
        })

    total_answered = len(results)
    wrong_count    = total_answered - correct_count
    score          = round((correct_count / total_answered) * 100) if total_answered else 0

    return jsonify({
        "quiz_id":         quiz_id,
        "score":           score,
        "total_questions": total_answered,
        "correct":         correct_count,
        "wrong":           wrong_count,
        "results":         results,
    }), 200


# ─────────────────────────────────────────────────────────────────────────────
# Helper
# ─────────────────────────────────────────────────────────────────────────────

def _save_request_log(topic, difficulty, total, raw_response=""):
    """Simpan log request LLM ke database. Tidak melempar exception."""
    try:
        log = RequestLog(
            topic        = topic,
            difficulty   = difficulty,
            total        = total,
            raw_response = raw_response,
        )
        db.session.add(log)
        db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"⚠️  [request_log] Gagal menyimpan log: {e}")
