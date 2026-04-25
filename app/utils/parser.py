import json
import re


def parse_quiz_response(raw_text: str, expected_total: int) -> list:
    """
    Membersihkan output LLM dari markdown fences / teks tambahan,
    mengekstrak JSON, dan memvalidasi struktur soal quiz.

    Raises:
        Exception — dengan pesan jelas jika JSON tidak valid.

    Returns:
        list of question dicts yang sudah tervalidasi.
    """
    # ── 1. Bersihkan markdown code fences ────────────────────────────
    cleaned = re.sub(r"```json\s*", "", raw_text)
    cleaned = re.sub(r"```\s*",     "", cleaned)
    cleaned = cleaned.strip()

    # ── 2. Ekstrak JSON object pertama yang ditemukan ────────────────
    json_match = re.search(r"\{[\s\S]*\}", cleaned)
    if not json_match:
        raise Exception("Tidak ditemukan JSON object dalam response LLM")

    # ── 3. Parse JSON ─────────────────────────────────────────────────
    try:
        parsed = json.loads(json_match.group())
    except json.JSONDecodeError as e:
        raise Exception(f"JSON tidak valid dari LLM: {str(e)}")

    # ── 4. Validasi key utama ─────────────────────────────────────────
    questions_raw = parsed.get("questions")
    if not questions_raw or not isinstance(questions_raw, list):
        raise Exception("Key 'questions' tidak ditemukan atau kosong dalam response LLM")

    if len(questions_raw) < expected_total:
        raise Exception(
            f"Jumlah soal kurang: diharapkan {expected_total}, "
            f"didapat {len(questions_raw)}"
        )

    # ── 5. Validasi setiap soal ───────────────────────────────────────
    validated = []
    for i, q in enumerate(questions_raw[:expected_total], start=1):
        # Cek field wajib
        for field in ("question", "options", "correct_answer", "explanation"):
            if field not in q:
                raise Exception(f"Soal #{i}: field '{field}' tidak ada")

        # Validasi options A/B/C/D
        opts = q["options"]
        if not isinstance(opts, dict):
            raise Exception(f"Soal #{i}: 'options' harus berupa object/dict")
        for key in ("A", "B", "C", "D"):
            if key not in opts:
                raise Exception(f"Soal #{i}: opsi '{key}' tidak ditemukan")
            if not str(opts[key]).strip():
                raise Exception(f"Soal #{i}: teks opsi '{key}' tidak boleh kosong")

        # Validasi correct_answer
        answer = str(q["correct_answer"]).strip().upper()
        if answer not in ("A", "B", "C", "D"):
            raise Exception(
                f"Soal #{i}: correct_answer '{answer}' tidak valid "
                f"(harus A / B / C / D)"
            )

        # Validasi question_text & explanation tidak kosong
        if not str(q["question"]).strip():
            raise Exception(f"Soal #{i}: teks pertanyaan tidak boleh kosong")
        if not str(q.get("explanation", "")).strip():
            raise Exception(f"Soal #{i}: explanation tidak boleh kosong")

        validated.append({
            "question":       q["question"].strip(),
            "options": {
                "A": str(opts["A"]).strip(),
                "B": str(opts["B"]).strip(),
                "C": str(opts["C"]).strip(),
                "D": str(opts["D"]).strip(),
            },
            "correct_answer": answer,
            "explanation":    q["explanation"].strip(),
        })

    return validated
