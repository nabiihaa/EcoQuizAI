import json
import logging
import os
from collections.abc import Callable
from pathlib import Path
from typing import TypeVar

from dotenv import load_dotenv
from groq import APIConnectionError, APIResponseValidationError, APIStatusError, APITimeoutError, Groq

logger = logging.getLogger(__name__)
Result = TypeVar("Result")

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


class AIProviderError(RuntimeError):
    """A provider failure with a safe message for quiz users."""


class AIConfigurationError(AIProviderError):
    """The provider credentials are missing or rejected."""


class AIUnavailableError(AIProviderError):
    """The provider is temporarily unavailable."""


class AITimeoutError(AIUnavailableError):
    """The provider did not respond in time."""


def request_groq_json(
    models: list[str],
    messages: list[dict[str, str]],
    parse: Callable[[dict], Result],
    *,
    temperature: float,
    timeout: float,
) -> Result:
    """Try each model once and return the first response that passes validation."""
    api_key = get_groq_api_key()
    if not api_key:
        logger.warning("Groq API key is missing or a placeholder")
        raise AIConfigurationError("The AI service is not configured. Please contact the site administrator.")

    invalid_response = AIProviderError("The AI service returned an incomplete or invalid response. Please try again.")
    failure = invalid_response

    with Groq(api_key=api_key, max_retries=0, timeout=timeout) as client:
        for model in models:
            try:
                response = client.chat.completions.create(
                    model=model,
                    messages=messages,
                    response_format={"type": "json_object"},
                    temperature=temperature,
                )
                try:
                    content = response.choices[0].message.content
                except (AttributeError, IndexError, TypeError):
                    raise ValueError("Missing completion message") from None
                if not isinstance(content, str) or not content.strip():
                    raise ValueError("Missing response content")

                content = content.strip()
                if content.startswith("```") and content.endswith("```"):
                    content = content.removeprefix("```json").removeprefix("```").removesuffix("```")
                data = json.loads(content)
                if not isinstance(data, dict):
                    raise ValueError("Expected a JSON object")
                return parse(data)
            except APITimeoutError:
                logger.warning("Groq model %s timed out", model)
                raise AITimeoutError("The AI service timed out. Please try again.") from None
            except APIConnectionError:
                logger.warning("Could not reach Groq for model %s", model)
                raise AIUnavailableError("The AI service could not be reached. Please try again shortly.") from None
            except APIStatusError as error:
                status = error.status_code
                logger.warning("Groq model %s returned HTTP %d", model, status)
                if status in (401, 403):
                    raise AIConfigurationError(
                        "The AI service could not authenticate. Please contact the site administrator."
                    ) from None
                if status in (408, 504):
                    raise AITimeoutError("The AI service timed out. Please try again.") from None
                if status == 429:
                    failure = AIUnavailableError("The AI service is rate limited. Please wait a moment and try again.")
                elif status == 498 or status >= 500:
                    failure = AIUnavailableError("The AI service is temporarily unavailable. Please try again shortly.")
                elif status in (404, 422) or (status == 400 and _is_model_error(error.body)):
                    failure = invalid_response
                else:
                    raise AIProviderError("The AI service could not complete the request. Please try again.") from None
            except (APIResponseValidationError, ValueError) as error:
                logger.warning("Groq model %s returned an invalid response (%s)", model, type(error).__name__)
                failure = invalid_response

    raise failure


def _is_model_error(body: object) -> bool:
    if not isinstance(body, dict):
        return False
    detail = body.get("error", body)
    return isinstance(detail, dict) and detail.get("code") in ("json_validate_failed", "model_decommissioned")
