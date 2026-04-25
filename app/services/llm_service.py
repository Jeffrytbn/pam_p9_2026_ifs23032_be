import requests
from app.config import Config


def call_llm(prompt: str) -> str:
    """
    Memanggil endpoint LLM Delcom / Custom.

    Request format (identik dengan asdos):
        POST {LLM_BASE_URL}/llm/chat
        { "token": "<LLM_TOKEN>", "chat": "<prompt>" }

    Response yang di-handle:
        { "response": "..." }   ← format utama asdos
        { "message":  "..." }   ← format alternatif
        string biasa            ← fallback

    Returns:
        str — teks mentah dari LLM

    Raises:
        Exception — jika LLM_BASE_URL / LLM_TOKEN belum dikonfigurasi,
                    atau jika request HTTP gagal.
    """
    if not Config.LLM_BASE_URL:
        raise Exception(
            "LLM_BASE_URL belum dikonfigurasi. "
            "Isi LLM_BASE_URL pada file .env"
        )

    if not Config.LLM_TOKEN:
        raise Exception(
            "LLM_TOKEN belum dikonfigurasi. "
            "Isi LLM_TOKEN pada file .env"
        )

    url     = f"{Config.LLM_BASE_URL}/llm/chat"
    payload = {
        "token": Config.LLM_TOKEN,
        "chat":  prompt,
    }

    response = requests.post(url, json=payload, timeout=120)

    # Debug (aktifkan saat development jika diperlukan)
    # print("LLM STATUS :", response.status_code)
    # print("LLM RESPONSE:", response.text)

    if response.status_code != 200:
        raise Exception(
            f"LLM request failed dengan status {response.status_code}: "
            f"{response.text[:200]}"
        )

    data = response.json()

    # Handle berbagai format response LLM
    if isinstance(data, str):
        return data

    if isinstance(data, dict):
        # Prioritas: "response" → "message" → fallback str(data)
        return data.get("response") or data.get("message") or str(data)

    return str(data)
