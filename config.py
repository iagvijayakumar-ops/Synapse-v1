import os
import logging
from dotenv import load_dotenv

# Load environment variables from .env file if present
load_dotenv()

logger = logging.getLogger("synapse.config")

GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "").strip()

# Server & Environment Configuration
PORT: int = int(os.getenv("PORT", "8000"))
ENVIRONMENT: str = os.getenv("ENVIRONMENT", "production").strip().lower()

# CORS configuration: comma-separated list of origins, or '*' for open CORS
ALLOWED_ORIGINS_RAW: str = os.getenv("ALLOWED_ORIGINS", "*").strip()
if ALLOWED_ORIGINS_RAW == "*" or not ALLOWED_ORIGINS_RAW:
    ALLOWED_ORIGINS = ["*"]
else:
    ALLOWED_ORIGINS = [origin.strip() for origin in ALLOWED_ORIGINS_RAW.split(",") if origin.strip()]

# Maximum PDF upload size in bytes (10 MB default)
MAX_UPLOAD_SIZE_BYTES: int = int(os.getenv("MAX_UPLOAD_SIZE_BYTES", str(10 * 1024 * 1024)))

if not GROQ_API_KEY:
    logger.warning("GROQ_API_KEY is not set. AI-dependent endpoints will fail if called.")
