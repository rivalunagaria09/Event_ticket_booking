"""Settings read from environment variables (with safe development defaults)."""
import os


def database_url() -> str:
    return os.environ.get("DATABASE_URL", "sqlite:///./event_booking.db")


def secret_key() -> str:
    # CHANGE THIS in real deployments: set SECRET_KEY in your .env / host settings.
    return os.environ.get("SECRET_KEY", "dev-only-secret-change-me-please-32chars")


def token_minutes() -> int:
    return int(os.environ.get("ACCESS_TOKEN_MINUTES", "60"))


def admin_emails() -> set[str]:
    """Emails that become 'admin' when they register (comma separated)."""
    raw = os.environ.get("ADMIN_EMAILS", "")
    return {e.strip().lower() for e in raw.split(",") if e.strip()}


def cors_origins() -> list[str]:
    raw = os.environ.get("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    return [o.strip() for o in raw.split(",") if o.strip()]
