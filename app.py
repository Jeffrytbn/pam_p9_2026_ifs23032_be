from app import create_app
from app.config import Config

app = create_app()

if __name__ == "__main__":
    print("╔══════════════════════════════════════════════════╗")
    print("║   AI Smart Learning Quiz Generator — Backend     ║")
    print("║   Nama   : Jeffry Tambunan                       ║")
    print("║   NIM    : ifs23032                              ║")
    print(f"║   URL    : http://127.0.0.1:{Config.APP_PORT}               ║")
    print(f"║   LLM    : {(Config.LLM_BASE_URL or '(belum dikonfigurasi)')[:38]:<38} ║")
    print("╚══════════════════════════════════════════════════╝")
    app.run(debug=True, port=Config.APP_PORT)
