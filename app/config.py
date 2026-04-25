import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    # ── Server ──────────────────────────────────────
    APP_PORT = int(os.getenv("APP_PORT", 5000))

    # ── Database ─────────────────────────────────────
    # Gunakan absolute path agar SQLite selalu bisa dibuat
    _BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    _DB_PATH  = os.path.join(_BASE_DIR, "db", "data.db")
    SQLALCHEMY_DATABASE_URI = f"sqlite:///{_DB_PATH}"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ── Security / JWT ───────────────────────────────
    SECRET_KEY          = "pam-p9-2026-secret-ifs23032"
    JWT_SECRET_KEY      = "jwt-secret-key-ifs23032-quiz"
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)

    # ── LLM (Delcom / Custom) ─────────────────────────
    # Sama persis dengan format .env asdos
    LLM_BASE_URL = os.getenv("LLM_BASE_URL", "")
    LLM_TOKEN    = os.getenv("LLM_TOKEN",    "")
