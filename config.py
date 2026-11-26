import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class Config:
    """Application configuration loaded from environment variables."""

    SECRET_KEY: str = os.getenv("SECRET_KEY", "dev-only-override-in-production")
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:postgres@localhost:5432/resume_parser",
    )
    UPLOAD_FOLDER: Path = Path(
        os.getenv("UPLOAD_FOLDER", str(BASE_DIR / "uploads"))
    ).resolve()
    MAX_CONTENT_LENGTH: int = (
        int(os.getenv("MAX_CONTENT_LENGTH_MB", "10")) * 1024 * 1024
    )
    ALLOWED_EXTENSIONS: frozenset[str] = frozenset({"pdf", "docx", "txt"})
    SPACY_MODEL: str = os.getenv("SPACY_MODEL", "en_core_web_sm")
