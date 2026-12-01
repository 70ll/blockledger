import os
from pathlib import Path

from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BACKEND_DIR / ".env")

DEFAULT_DATABASE_URL = (
    "mysql+pymysql://blockledger:<set-local-password>@127.0.0.1:3306/"
    "blockledger?charset=utf8mb4"
)


def get_database_url() -> str:
    """Return the configured SQLAlchemy database URL."""
    return os.getenv("DATABASE_URL", DEFAULT_DATABASE_URL)
