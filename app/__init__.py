import os
from flask import Flask, jsonify
from app.config import Config
from app.extensions import db, jwt, cors
from app.routes.auth_routes import auth_bp
from app.routes.quiz_routes import quiz_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Pastikan folder db/ ada (untuk SQLite)
    db_dir = os.path.join(os.path.abspath(os.path.dirname(__file__)), "..", "db")
    os.makedirs(db_dir, exist_ok=True)

    # ── Init extensions ──────────────────────────────────────────────
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={r"/*": {"origins": "*"}})

    # ── Register blueprints ──────────────────────────────────────────
    app.register_blueprint(auth_bp)
    app.register_blueprint(quiz_bp)

    # ── Root endpoint ────────────────────────────────────────────────
    @app.route("/", methods=["GET"])
    def index():
        return jsonify({
            "message": "AI Smart Learning Quiz Generator API — Dibuat oleh Jeffry Tambunan (ifs23032)",
            "version": "2.0.0",
            "endpoints": {
                "POST /auth/login":             "Login dan dapatkan JWT token",
                "POST /quizzes/generate":        "Generate quiz baru dengan AI [Protected]",
                "GET  /quizzes":                 "Daftar quiz history (pagination) [Protected]",
                "GET  /quizzes/<id>":             "Detail quiz + soal-soal [Protected]",
                "POST /quizzes/<id>/submit":      "Submit jawaban & hitung skor [Protected]",
            },
        })

    # ── Buat tabel & seed default user ──────────────────────────────
    with app.app_context():
        # Import semua model agar SQLAlchemy aware sebelum create_all
        from app.models.user_model        import User          # noqa: F401
        from app.models.quiz_model        import Quiz          # noqa: F401
        from app.models.question_model    import Question      # noqa: F401
        from app.models.request_log_model import RequestLog    # noqa: F401

        db.create_all()
        _seed_default_user()

    return app


def _seed_default_user():
    from app.models.user_model import User

    if not User.query.filter_by(username="admin").first():
        admin = User(username="admin")
        admin.set_password("admin123")
        db.session.add(admin)
        db.session.commit()
        print("✅ Default user seeded  : admin / admin123")
    else:
        print("ℹ️  Default user exists  : admin / admin123")
