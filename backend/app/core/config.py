import os
from pathlib import Path
from typing import Dict, List, Set

from dotenv import load_dotenv

# Resolve backend/.env relative to this file so uvicorn/alembic work from anywhere
BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(BASE_DIR / ".env")

# Core application settings
APP_TITLE: str = "HireLens API"
APP_VERSION: str = "1.0.0"
APP_DESCRIPTION: str = "Resume analyzer and job matcher API"

# Security & Upload Constants
MAX_FILE_SIZE_BYTES: int = 5 * 1024 * 1024  # 5 MB
ALLOWED_EXTENSIONS: Set[str] = {".pdf", ".docx"}

ALLOWED_MIME_TYPES: Set[str] = {
    "application/pdf",
    "application/x-pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    "application/msword",
}

# Magic byte signatures for safe file identification
MAGIC_BYTES: Dict[str, List[bytes]] = {
    ".pdf": [b"%PDF-"],
    ".docx": [b"PK\x03\x04"],
}

ENVIRONMENT: str = os.getenv("ENVIRONMENT", "development").strip().lower()
IS_PRODUCTION: bool = ENVIRONMENT == "production"

# CORS settings: explicit origins only. No wildcard, no regex.
_DEFAULT_DEV_ORIGINS = (
    "http://localhost:3000,http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:5174,http://127.0.0.1:5174,http://localhost:8000,"
    "http://127.0.0.1:8000,http://localhost:8001,http://127.0.0.1:8001"
)
raw_cors_origins: str = os.getenv("CORS_ORIGINS", "" if IS_PRODUCTION else _DEFAULT_DEV_ORIGINS)
CORS_ORIGINS: List[str] = [origin.strip().rstrip("/") for origin in raw_cors_origins.split(",") if origin.strip()]

# Optional extra Host header allowlist (comma-separated) enforced via TrustedHostMiddleware
raw_allowed_hosts: str = os.getenv("ALLOWED_HOSTS", "")
ALLOWED_HOSTS: List[str] = [h.strip() for h in raw_allowed_hosts.split(",") if h.strip()]

# Base directories (BASE_DIR defined above for dotenv loading)
UPLOAD_DIR: Path = BASE_DIR / "uploads"

# Server Settings
PORT: int = int(os.getenv("PORT", "8001"))
DEBUG: bool = (not IS_PRODUCTION) and os.getenv("DEBUG", "False").lower() in ("true", "1", "yes")

# Database Settings
def normalize_database_url(url: str) -> str:
    """Managed Postgres (Render, Neon, Heroku) hands out postgres:// or postgresql://; SQLAlchemy needs the psycopg3 driver spelled out."""
    if url.startswith(("postgres://", "postgresql://")):
        return "postgresql+psycopg://" + url.split("://", 1)[1]
    return url


DATABASE_URL: str = normalize_database_url(os.getenv("DATABASE_URL", "sqlite:///./hirelens.db"))

# JWT Settings
_DEFAULT_JWT_SECRET = "hirelens-dev-secret-key-do-not-use-in-production-123456789"
JWT_SECRET_KEY: str = os.getenv("JWT_SECRET_KEY", _DEFAULT_JWT_SECRET)
JWT_ALGORITHM: str = os.getenv("JWT_ALGORITHM", "HS256")
JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))


def validate_production_config() -> None:
    """Fail fast on unsafe settings when ENVIRONMENT=production."""
    if ENVIRONMENT.lower() != "production":
        return

    errors: List[str] = []

    if JWT_SECRET_KEY.strip() in {_DEFAULT_JWT_SECRET, "change-this-to-a-secure-random-secret-key-in-production", ""}:
        errors.append("JWT_SECRET_KEY must be set to a secure, non-default value.")
    elif len(JWT_SECRET_KEY) < 32:
        errors.append("JWT_SECRET_KEY must be at least 32 characters.")

    if JWT_ALGORITHM != "HS256":
        errors.append("JWT_ALGORITHM must be HS256.")

    if DATABASE_URL.startswith("sqlite"):
        errors.append("DATABASE_URL must point to PostgreSQL in production (sqlite is dev/test only).")

    if not CORS_ORIGINS:
        errors.append("CORS_ORIGINS must list explicit frontend origins in production.")
    for origin in CORS_ORIGINS:
        if "*" in origin:
            errors.append(f"Wildcard CORS origin {origin!r} is prohibited in production.")
        elif not origin.startswith("https://"):
            errors.append(f"CORS_ORIGINS entry {origin!r} must be an explicit https:// origin.")

    if errors:
        raise RuntimeError("Production configuration error: " + " ".join(errors))
