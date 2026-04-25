from app.services.llm_service import call_llm
from app.utils.parser import parse_quiz_response

# ── Konfigurasi retry ─────────────────────────────────────────────────────
MAX_RETRIES = 2   # maksimal 2 kali percobaan ulang jika output AI invalid


def _build_prompt(topic: str, difficulty: str, total: int) -> str:
    """Membangun prompt yang dikirim ke LLM."""
    return f"""
Kamu adalah generator soal kuis akademik yang andal.
Buat tepat {total} soal pilihan ganda tentang topik "{topic}" \
dengan tingkat kesulitan "{difficulty}".

Aturan yang WAJIB diikuti:
- Setiap soal HARUS memiliki tepat 4 opsi: A, B, C, D
- correct_answer hanya boleh berisi salah satu huruf: A, B, C, atau D
- explanation wajib ada dan minimal 1 kalimat yang menjelaskan alasan jawaban benar
- Sesuaikan kesulitan: easy = dasar/konsep, medium = penerapan, hard = analisis lanjutan
- Variatifkan jawaban benar (jangan semua A atau semua pilihan sama)

Kembalikan HANYA JSON murni tanpa markdown, tanpa kode blok, tanpa teks tambahan:
{{
  "questions": [
    {{
      "question": "Teks pertanyaan?",
      "options": {{
        "A": "Opsi A",
        "B": "Opsi B",
        "C": "Opsi C",
        "D": "Opsi D"
      }},
      "correct_answer": "A",
      "explanation": "Penjelasan mengapa jawaban ini benar."
    }}
  ]
}}
""".strip()


def generate_quiz(topic: str, difficulty: str, total: int) -> list:
    """
    Fungsi utama generate quiz:
      1. Bangun prompt
      2. Panggil LLM via llm_service
      3. Parse & validasi via parser
      4. Retry jika output invalid (maks MAX_RETRIES kali)

    Returns:
        list of validated question dicts

    Raises:
        Exception — setelah semua retry habis dan tetap gagal
    """
    prompt       = _build_prompt(topic, difficulty, total)
    last_error   = None
    attempts     = MAX_RETRIES + 1   # total percobaan = 1 pertama + N retry

    for attempt in range(1, attempts + 1):
        try:
            raw_text  = call_llm(prompt)
            questions = parse_quiz_response(raw_text, expected_total=total)
            return questions

        except Exception as e:
            last_error = e
            print(f"⚠️  [quiz_service] Percobaan {attempt}/{attempts} gagal: {e}")

            if attempt < attempts:
                # Tambahkan instruksi penegasan pada retry berikutnya
                prompt = (
                    f"PERHATIAN: Percobaan sebelumnya gagal karena: {e}\n\n"
                    f"Coba lagi dengan KETAT mengikuti format JSON yang diminta.\n\n"
                ) + _build_prompt(topic, difficulty, total)

    raise Exception(
        f"Gagal generate quiz setelah {attempts} percobaan. "
        f"Error terakhir: {last_error}"
    )
