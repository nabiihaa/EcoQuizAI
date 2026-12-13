import os
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).resolve().parent.parent / ".env"

PLACEHOLDER_KEYS = {
    "",
    "your_groq_api_key_here",
    "your-groq-api-key",
    "replace_me",
    "none",
    "null",
}

# Verified generative Groq models in priority order
GROQ_TEXT_MODELS = [
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
    "llama-3.1-8b-instant",
    "openai/gpt-oss-20b",
]

# Fast models for lightweight topic classification
GROQ_VALIDATOR_MODELS = [
    "llama-3.1-8b-instant",
    "openai/gpt-oss-120b",
    "llama-3.3-70b-versatile",
    "openai/gpt-oss-20b",
]


def get_groq_api_key() -> str:
    """Reload backend/.env and return GROQ_API_KEY if it is configured and not a placeholder."""
    load_dotenv(dotenv_path=ENV_PATH, override=True)
    key = os.getenv("GROQ_API_KEY", "").strip()
    if key.lower() in PLACEHOLDER_KEYS:
        return ""
    return key


def is_groq_configured() -> bool:
    """Return True only when a non-placeholder GROQ_API_KEY is present."""
    return bool(get_groq_api_key())


def is_auth_error(err: Exception) -> bool:
    """Return True if an exception indicates an invalid or unauthorized Groq API key."""
    msg = str(err).lower()
    return "401" in msg or "invalid_api_key" in msg or "invalid api key" in msg
