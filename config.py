import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file
load_dotenv()

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# LLM Providers Configuration
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")

# Gemini fallback/compatibility
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
TEXT_MODEL = os.getenv("GEMINI_TEXT_MODEL", "gemini-flash-latest")
IMAGE_MODEL = os.getenv("GEMINI_IMAGE_MODEL", "gemini-3.5-flash")

# Groq and Mistral models
GROQ_TEXT_MODEL = os.getenv("GROQ_TEXT_MODEL", "llama-3.3-70b-versatile")
GROQ_VISION_MODEL = os.getenv("GROQ_VISION_MODEL", "llama-3.2-11b-vision-preview")

MISTRAL_TEXT_MODEL = os.getenv("MISTRAL_TEXT_MODEL", "mistral-large-latest")
MISTRAL_VISION_MODEL = os.getenv("MISTRAL_VISION_MODEL", "pixtral-12b-2409")

# Database configuration
DATABASE_PATH = Path(
    os.getenv(
        "DATABASE_PATH",
        "database/smartfabric.db"
    )
)

if not DATABASE_PATH.is_absolute():
    DATABASE_PATH = BASE_DIR / DATABASE_PATH

# Generated images directory
GENERATED_DIR = Path(
    os.getenv(
        "GENERATED_DIR",
        "generated/designs"
    )
)

if not GENERATED_DIR.is_absolute():
    GENERATED_DIR = BASE_DIR / GENERATED_DIR

# Maximum uploaded image size
MAX_UPLOAD_MB = int(
    os.getenv("MAX_UPLOAD_MB", "10")
)

# Create required directories
DATABASE_PATH.parent.mkdir(
    parents=True,
    exist_ok=True
)

GENERATED_DIR.mkdir(
    parents=True,
    exist_ok=True
)


def validate_config():
    """
    Check whether the active LLM provider API key is configured.
    """
    if LLM_PROVIDER == "groq":
        return bool(GROQ_API_KEY and GROQ_API_KEY != "your_groq_api_key_here")
    elif LLM_PROVIDER == "mistral":
        return bool(MISTRAL_API_KEY and MISTRAL_API_KEY != "your_mistral_api_key_here")
    else:
        return bool(GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here")