
import os
from pathlib import Path

from dotenv import load_dotenv


# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Load environment variables
load_dotenv(BASE_DIR / ".env")


# Gemini configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

GEMINI_MODEL = os.getenv(
    "GEMINI_MODEL",
    "gemini-2.5-flash"
)

EMBEDDING_MODEL = os.getenv(
    "EMBEDDING_MODEL",
    "gemini-embedding-001"
)


# Database configuration
CHROMA_DB_PATH = BASE_DIR / "chroma_db"

COLLECTION_NAME = "tripmate_destination_guides"

EMBEDDING_DIMENSION=768


# Application configuration
APP_NAME = "TripMate"

LOG_DIR = BASE_DIR / "logs"


def validate_settings():
    """
    Validate required application settings.
    """

    if not GOOGLE_API_KEY:
        raise ValueError(
            "GOOGLE_API_KEY is missing. "
            "Please configure it in your .env file."
        )
