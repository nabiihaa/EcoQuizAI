import re
from email_validator import validate_email, EmailNotValidError

def validate_email_format(email: str) -> None:
    """
    Validates email format.
    Rejects emails with missing '@', illegal characters (e.g. xy#@gmail.com or xyz@#.com),
    or invalid domain structure.
    """
    if not email or not isinstance(email, str):
        raise ValueError("Email address is required.")

    email = email.strip()

    if "@" not in email:
        raise ValueError("Invalid email: Email address must contain an '@' symbol.")

    # Strict regex pattern checking:
    # Local part: alphanumeric, dot, underscore, percent, plus, hyphen ONLY. (rejects #, $, etc.)
    # Domain part: alphanumeric, dot, hyphen ONLY. (rejects #, !, etc.)
    # TLD: at least 2 alpha characters.
    strict_pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(strict_pattern, email):
        raise ValueError("Invalid email: Email format is invalid (e.g., 'xy#@gmail.com' or 'xyz@#.com' are not allowed).")

    try:
        validate_email(email, check_deliverability=False)
    except EmailNotValidError as e:
        raise ValueError(f"Invalid email: {str(e)}")

def validate_password_strength(password: str) -> None:
    """
    Validates password strength criteria:
    - Minimum 8 characters
    - At least 1 uppercase letter
    - At least 1 lowercase letter
    - At least 1 digit
    - At least 1 special character
    """
    if not password or not isinstance(password, str):
        raise ValueError("Password is required.")

    if len(password) < 8:
        raise ValueError("Password is too weak: Must be at least 8 characters long.")

    if not re.search(r"[A-Z]", password):
        raise ValueError("Password is too weak: Must contain at least one uppercase letter (A-Z).")

    if not re.search(r"[a-z]", password):
        raise ValueError("Password is too weak: Must contain at least one lowercase letter (a-z).")

    if not re.search(r"[0-9]", password):
        raise ValueError("Password is too weak: Must contain at least one number (0-9).")

    if not re.search(r"[^a-zA-Z0-9]", password):
        raise ValueError("Password is too weak: Must contain at least one special character (e.g. !@#$%^&*).")


# =====================================================================
# ENVIRONMENTAL TOPIC VALIDATION
# =====================================================================

LOREM_WORDS = {
    "lorem", "ipsum", "dolor", "sit", "amet", "consectetur", "adipiscing",
    "elit", "sed", "do", "eiusmod", "tempor", "incididunt", "labore", "dolore",
    "magna", "aliqua", "enim", "ad", "minim", "veniam", "quis", "nostrud"
}

PRESET_TOPICS = {
    "water conservation",
    "climate change",
    "biodiversity",
    "renewable energy",
    "waste management",
    "ocean conservation",
    "air pollution",
    "sustainable living",
    "deforestation",
    "plastic pollution",
}

# Used ONLY as a transient network-error safety net (never as a closed whitelist when AI is available)
FALLBACK_ECO_WORDS = {
    "water", "ocean", "marine", "sea", "river", "lake", "wetland", "coral", "reef",
    "climate", "warming", "carbon", "greenhouse", "emissions", "biodiversity",
    "species", "wildlife", "forest", "deforestation", "reforestation", "trees",
    "conservation", "renewable", "solar", "wind", "hydro", "geothermal", "energy",
    "waste", "plastic", "microplastics", "pollution", "recycling", "recycle",
    "compost", "composting", "sustainable", "sustainability", "ecology", "ecosystem",
    "ozone", "agriculture", "permaculture", "soil", "smog", "green", "nature",
    "planet", "earth", "habitat", "environment", "environmental", "ev", "evs",
    "electric", "tesla", "hybrid", "fashion", "thrift", "thrifting", "textile",
    "zero", "organic", "eco", "glacier", "acidification", "overfishing", "circular",
}


class AIConfigurationError(RuntimeError):
    """Raised when the Groq API key is missing, placeholder, or rejected (401)."""


def _check_gibberish(stripped: str) -> str | None:
    """Return an error reason if topic is obvious gibberish or filler, else None."""
    if len(stripped) < 2:
        return "Topic must be at least 2 characters long."

    if len(stripped) > 80:
        return "Topic must be 80 characters or fewer."

    # Reject excessive repeating characters (e.g. aaaaa, 11111)
    if re.search(r"(.)\1{3,}", stripped):
        return f"'{stripped}' appears to be invalid or repeating characters."

    words = re.findall(r"[a-zA-Z]+", stripped.lower())
    if not words:
        return "Topic must contain readable text."

    if any(w in LOREM_WORDS for w in words):
        return "Filler text like 'lorem ipsum' is not allowed. Please enter an environmental topic."

    # Reject long consonant-only smashes or keyboard mashes (e.g. asdfghjkl, qwrtyp); short acronyms like 'EV' (<4) are allowed
    for w in words:
        if len(w) >= 4 and not re.search(r"[aeiouy]", w):
            return f"'{w}' does not appear to be a real word. Please enter a valid topic."
        if len(w) >= 6 and re.search(r"[bcdfghjklmnpqrstvwxz]{5,}", w):
            return f"'{w}' looks like random keystrokes. Please enter a valid topic."

    return None


def validate_environmental_topic(topic: str) -> tuple[bool, str]:
    """
    Validates if a topic is a legitimate environmental or sustainability topic.
    Uses Tier 1 anti-gibberish heuristics followed by Groq AI semantic classification
    so valid topics (e.g. EV, Tesla car, sustainable fashion) are never blocked by
    a rigid keyword list.
    Raises AIConfigurationError if GROQ_API_KEY is missing or invalid (401).
    """
    if not topic or not isinstance(topic, str):
        return False, "Topic cannot be empty. Please enter an environmental topic."

    stripped = topic.strip()
    gibberish_error = _check_gibberish(stripped)
    if gibberish_error:
        return False, gibberish_error

    lower_topic = stripped.lower()
    if lower_topic in PRESET_TOPICS:
        return True, "Valid environmental topic."

    import json
    import logging
    from utils.groq_client import get_groq_api_key, GROQ_VALIDATOR_MODELS, is_auth_error

    api_key = get_groq_api_key()
    if not api_key:
        raise AIConfigurationError(
            "Groq API key is not configured in backend/.env. Please add a valid GROQ_API_KEY to enable AI topic validation and quiz generation."
        )

    from groq import Groq
    client = Groq(api_key=api_key)
    last_error = None

    system_prompt = (
        "You are a fair, intelligent topic validator for EcoQuizAI, an environmental and sustainability learning platform.\n"
        "Determine if the user's topic is genuinely related to ANY aspect of:\n"
        "- Environmental science, climate change, ecology, earth science, wildlife, biodiversity, ecosystems, oceans, forests\n"
        "- Sustainability, green living, sustainable fashion, thrifting, circular economy, zero waste, composting, recycling\n"
        "- Clean energy & green technology, including electric vehicles (EV, Tesla cars), solar/wind power, batteries, green buildings, public transit, sustainable food/agriculture\n"
        "- Pollution, carbon footprint, conservation, resource management\n"
        "Accept everyday or broad terms (like 'EV', 'tesla car', 'sustainable fashion', 'bees', 'plastic bottles') when they connect to sustainability or the environment.\n"
        "Reject gibberish, jokes, insults, or completely unrelated topics with no sustainability angle (like celebrity gossip, video game cheats, calculus homework, movie reviews).\n"
        'Return valid JSON only: {"is_valid": boolean, "reason": string}'
    )

    for model_name in GROQ_VALIDATOR_MODELS:
        try:
            res = client.chat.completions.create(
                model=model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": f"Topic: {stripped}"},
                ],
                response_format={"type": "json_object"},
                temperature=0.0,
                timeout=8.0,
            )
            raw = res.choices[0].message.content.strip()
            data = json.loads(raw)
            if not data.get("is_valid"):
                reason = data.get("reason") or f"'{stripped}' is not recognized as an environmental or sustainability topic."
                return False, reason
            return True, "Valid environmental topic."
        except Exception as err:
            if is_auth_error(err):
                raise AIConfigurationError(
                    "Your GROQ_API_KEY in backend/.env was rejected (401 Invalid API Key). Please update it with a valid Groq key."
                ) from err
            logging.getLogger(__name__).warning(f"Groq validator model {model_name} failed: {err}")
            last_error = err

    # Only if Groq experienced a transient outage/timeout (NOT auth failure): check whole words
    words = set(re.findall(r"[a-zA-Z]+", lower_topic))
    if words & FALLBACK_ECO_WORDS:
        return True, "Valid environmental topic."

    raise RuntimeError(f"AI topic validation is temporarily unavailable: {last_error}")
