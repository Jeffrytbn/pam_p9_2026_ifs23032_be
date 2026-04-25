# 🧠 AI Smart Learning Quiz Generator — Backend API

> **PAM Modul 9 — Studi Kasus**  
> **Nama  :** Jeffry Tambunan  
> **NIM   :** ifs23032

Backend REST API berbasis **Python Flask** untuk generate soal kuis secara otomatis menggunakan AI (via LLM Delcom / Custom), dilengkapi autentikasi JWT dan penyimpanan history quiz ke SQLite.

---

## 📁 Struktur Project

```
pam_p9_2026_ifs23032_be/
├── app/
│   ├── __init__.py              ← create_app() + seed admin
│   ├── config.py                ← Konfigurasi env vars
│   ├── extensions.py            ← SQLAlchemy, JWT, CORS
│   ├── models/
│   │   ├── user_model.py
│   │   ├── quiz_model.py
│   │   ├── question_model.py
│   │   └── request_log_model.py ← Request log ke LLM
│   ├── routes/
│   │   ├── auth_routes.py       ← POST /auth/login
│   │   └── quiz_routes.py       ← Generate, List, Detail, Submit
│   ├── services/
│   │   ├── llm_service.py       ← Panggil Delcom LLM
│   │   └── quiz_service.py      ← Orchestrator + retry
│   └── utils/
│       ├── jwt_helper.py        ← Decorator @token_required
│       └── parser.py            ← Parse & validasi output LLM
├── db/
│   └── data.db                  ← SQLite (auto-created)
├── app.py                       ← Entry point
├── requirements.txt
├── .env.example
├── app.http                     ← File test HTTP request
└── README.md
```

---

## ⚡ Cara Menjalankan

### 1. Masuk ke folder project
```bash
cd pam_p9_2026_ifs23032_be
```

### 2. Buat virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / Mac
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Konfigurasi environment
```bash
cp .env.example .env
```

Edit file `.env`:
```env
APP_PORT=5000

LLM_BASE_URL=https://your-llm-url.com
LLM_TOKEN=your-token-here
```

### 5. Jalankan server
```bash
python app.py
```

Server berjalan di: **http://127.0.0.1:5000**

> Saat pertama kali dijalankan, database SQLite otomatis dibuat dan akun **admin / admin123** di-seed.

---

## 🔑 Akun Default

| Username | Password  |
|----------|-----------|
| `admin`  | `admin123` |

---

## 🌐 API Endpoints

Base URL: `http://127.0.0.1:5000`

### 1. Login
```
POST /auth/login
```
**Request:**
```json
{ "username": "admin", "password": "admin123" }
```
**Response 200:**
```json
{
  "message": "Login success",
  "token": "<jwt_token>",
  "user": { "id": 1, "username": "admin" }
}
```

---

### 2. Generate Quiz
```
POST /quizzes/generate
Authorization: Bearer <token>
```
**Request:**
```json
{ "topic": "OOP", "difficulty": "medium", "total": 5 }
```
- `difficulty`: `easy` | `medium` | `hard`
- `total`: 1 – 10

**Response 200:**
```json
{
  "quiz_id": 1,
  "topic": "OOP",
  "difficulty": "medium",
  "total_questions": 5,
  "questions": [
    {
      "question": "Apa itu encapsulation?",
      "options": { "A": "...", "B": "...", "C": "...", "D": "..." },
      "correct_answer": "A",
      "explanation": "..."
    }
  ]
}
```

---

### 3. Get Quiz History (Pagination)
```
GET /quizzes?page=1&per_page=10
Authorization: Bearer <token>
```
**Response 200:**
```json
{
  "data": [
    { "id": 1, "topic": "OOP", "difficulty": "medium", "total_questions": 5, "created_at": "..." }
  ],
  "page": 1,
  "per_page": 10,
  "total": 5,
  "total_pages": 1
}
```

---

### 4. Get Quiz Detail
```
GET /quizzes/<quiz_id>
Authorization: Bearer <token>
```
**Response 200:**
```json
{
  "id": 1,
  "topic": "OOP",
  "difficulty": "medium",
  "total_questions": 5,
  "created_at": "...",
  "questions": [
    {
      "id": 10,
      "question_text": "...",
      "option_a": "...", "option_b": "...", "option_c": "...", "option_d": "...",
      "correct_answer": "B",
      "explanation": "..."
    }
  ]
}
```

---

### 5. Submit Jawaban
```
POST /quizzes/<quiz_id>/submit
Authorization: Bearer <token>
```
**Request:**
```json
{
  "answers": [
    { "question_id": 1, "answer": "A" },
    { "question_id": 2, "answer": "B" }
  ]
}
```
**Response 200:**
```json
{
  "quiz_id": 1,
  "score": 80,
  "total_questions": 5,
  "correct": 4,
  "wrong": 1,
  "results": [
    { "question_id": 1, "your_answer": "A", "correct_answer": "A", "is_correct": true, "explanation": "..." }
  ]
}
```

---

## 🗄️ Database Schema

```
users         → id, username, password_hash
quizzes       → id, topic, difficulty, total_questions, created_at, created_by
questions     → id, quiz_id, question_text, option_a/b/c/d, correct_answer, explanation
request_logs  → id, topic, difficulty, total, prompt, raw_response, created_at
```

---

## 📦 Dependencies

```
flask, flask-cors, flask-sqlalchemy, flask-jwt-extended,
werkzeug, requests, python-dotenv, sqlalchemy
```
