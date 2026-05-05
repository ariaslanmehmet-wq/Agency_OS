"""
Agency OS V3.0 — Merkezi Ayar Yönetimi
=======================================
Tüm çevre değişkenlerini ve sistem sabitlerini tek noktadan yönetir.
Diğer modüller buradan import ederek ayarlara erişir.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# .env dosyasını yükle
load_dotenv()


class Settings:
    """Merkezi yapılandırma sınıfı."""

    # ─── Proje Yolları ─────────────────────────────────────────
    BASE_DIR = Path(__file__).resolve().parent.parent
    DATA_DIR = BASE_DIR / "data"
    DB_PATH = DATA_DIR / "agency_os.db" # Eski SQLite yolu (artık yedek veya kullanılmayacak)
    CHROMA_DIR = DATA_DIR / "chroma_db"
    LOGS_DIR = DATA_DIR / "logs"
    KNOWLEDGE_DIR = BASE_DIR / "memory" / "knowledge_base"
    GENERATED_PROJECTS_DIR = BASE_DIR / "generated_projects"

    # ─── Veritabanı ────────────────────────────────────────────
    DATABASE_URL: str = os.environ.get("DATABASE_URL", "")

    # ─── LLM API Anahtarları ───────────────────────────────────
    GEMINI_API_KEY: str = os.environ.get("GEMINI_API_KEY", "")
    OPENROUTER_API_KEY: str = os.environ.get("OPENROUTER_API_KEY", "")
    XAI_API_KEY: str = os.environ.get("XAI_API_KEY", "")

    # ─── LLM Model Ayarları ───────────────────────────────────
    PRIMARY_MODEL: str = "gemini/gemini-2.5-flash"
    FALLBACK_MODEL_1: str = "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"
    FALLBACK_MODEL_2: str = "openrouter/qwen/qwen3-next-80b-a3b-instruct:free"
    LLM_TEMPERATURE: float = 0.7
    LLM_MAX_TOKENS: int = 4096

    # ─── E-posta (SMTP) ───────────────────────────────────────
    SMTP_EMAIL: str = os.environ.get("SMTP_EMAIL", "")
    SMTP_PASSWORD: str = os.environ.get("SMTP_PASSWORD", "")
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587

    # ─── E-posta Güvenlik Limitleri ────────────────────────────
    DAILY_EMAIL_LIMIT: int = 50  # Günlük maksimum e-posta
    EMAIL_SANDBOX_MODE: bool = True  # True = tüm mailler kendi adresine gider

    # ─── SerpAPI (Google Maps) ─────────────────────────────────
    SERPAPI_KEY: str = os.environ.get("SERPAPI_KEY", "")

    # ─── Stripe Ödeme ─────────────────────────────────────────
    STRIPE_SECRET_KEY: str = os.environ.get("STRIPE_SECRET_KEY", "")
    STRIPE_WEBHOOK_SECRET: str = os.environ.get("STRIPE_WEBHOOK_SECRET", "")
    STRIPE_PRICE_ID: str = os.environ.get("STRIPE_PRICE_ID", "")

    # ─── GitHub Teslimat ──────────────────────────────────────
    GITHUB_TOKEN: str = os.environ.get("GITHUB_TOKEN", "")

    # ─── Webhook Sunucu ───────────────────────────────────────
    WEBHOOK_HOST: str = os.environ.get("WEBHOOK_HOST", "0.0.0.0")
    WEBHOOK_PORT: int = int(os.environ.get("WEBHOOK_PORT", "8000"))
    PORT: int = int(os.environ.get("PORT", "8080"))

    # ─── Google Cloud ─────────────────────────────────────────
    GCP_PROJECT_ID: str = os.environ.get("GCP_PROJECT_ID", "unity-asistan")

    # ─── ChromaDB (Vektör Hafıza) ─────────────────────────────
    CHROMA_COLLECTION_SESSIONS: str = "session_memory"
    CHROMA_COLLECTION_KNOWLEDGE: str = "knowledge_base"
    CHROMA_COLLECTION_STRATEGY: str = "strategy_log"

    # ─── Varsayılan Hedef ─────────────────────────────────────
    DEFAULT_SECTOR: str = "veteriner"
    DEFAULT_LOCATION: str = "bandırma"

    @classmethod
    def ensure_dirs(cls):
        """Gerekli dizinleri oluşturur."""
        for dir_path in [cls.DATA_DIR, cls.CHROMA_DIR, cls.LOGS_DIR,
                         cls.KNOWLEDGE_DIR, cls.GENERATED_PROJECTS_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

    @classmethod
    def validate(cls) -> dict:
        """API anahtarlarının durumunu raporlar."""
        return {
            "gemini": "✅" if cls.GEMINI_API_KEY else "❌",
            "openrouter": "✅" if cls.OPENROUTER_API_KEY else "❌",
            "xai": "✅" if cls.XAI_API_KEY else "❌",
            "smtp": "✅" if cls.SMTP_EMAIL and cls.SMTP_EMAIL != "sizin.email@gmail.com" else "❌",
            "serpapi": "✅" if cls.SERPAPI_KEY else "❌",
            "stripe": "✅" if cls.STRIPE_SECRET_KEY else "❌",
            "github": "✅" if cls.GITHUB_TOKEN else "❌",
            "gcp": "✅" if cls.GCP_PROJECT_ID else "❌",
        }

    @classmethod
    def print_status(cls):
        """Sistem durumunu konsola yazdırır."""
        status = cls.validate()
        print("\n╔══════════════════════════════════════════╗")
        print("║    🚀 AGENCY OS V3.0 — System Status     ║")
        print("╠══════════════════════════════════════════╣")
        for key, val in status.items():
            print(f"║  {val} {key:<20}                  ║")
        print("╚══════════════════════════════════════════╝\n")


# Modül yüklendiğinde dizinleri garanti et
Settings.ensure_dirs()
