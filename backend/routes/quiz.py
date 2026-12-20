import logging

from fastapi import APIRouter, HTTPException, status
from schemas.quiz import QuizRequest, QuizResponse, TopicValidateRequest, TopicValidateResponse
from services.ai_service import AIService
from utils.groq_client import AIConfigurationError, AIProviderError, AITimeoutError, AIUnavailableError
from utils.validation import validate_environmental_topic

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/quiz", tags=["Quiz"])
ai_service = AIService()


def _provider_http_error(error: AIProviderError) -> HTTPException:
    if isinstance(error, AITimeoutError):
        code = status.HTTP_504_GATEWAY_TIMEOUT
    elif isinstance(error, (AIConfigurationError, AIUnavailableError)):
        code = status.HTTP_503_SERVICE_UNAVAILABLE
    else:
        code = status.HTTP_502_BAD_GATEWAY
    return HTTPException(status_code=code, detail=str(error))


@router.post("/validate-topic", response_model=TopicValidateResponse)
def validate_topic_endpoint(req: TopicValidateRequest):
    """Validate that a user-submitted topic relates to the environment."""
    try:
        is_valid, reason = validate_environmental_topic(req.topic)
        return TopicValidateResponse(is_valid=is_valid, reason=reason)
    except AIProviderError as error:
        raise _provider_http_error(error) from None
    except Exception as error:
        logger.error("Unexpected topic validation failure (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not validate the topic. Please try again.",
        ) from None


@router.post("/generate", response_model=QuizResponse)
def generate_quiz(req: QuizRequest):
    try:
        is_valid, reason = validate_environmental_topic(req.topic)
        if not is_valid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=reason or f"'{req.topic}' is not a valid environmental or sustainability topic.",
            )

        return ai_service.generate_quiz(
            topic=req.topic,
            difficulty=req.difficulty,
            question_count=req.question_count,
            learning_goal=req.learning_goal or "Sustainability",
            target_audience=req.target_audience or "teens",
        )
    except HTTPException:
        raise
    except AIProviderError as error:
        raise _provider_http_error(error) from None
    except Exception as error:
        logger.error("Unexpected quiz generation failure (%s)", type(error).__name__)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Could not generate a quiz. Please try again.",
        ) from None
