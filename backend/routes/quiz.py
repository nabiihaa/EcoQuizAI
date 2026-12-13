from fastapi import APIRouter, HTTPException, status
from schemas.quiz import QuizRequest, QuizResponse, TopicValidateRequest, TopicValidateResponse
from services.ai_service import AIService
from utils.validation import validate_environmental_topic, AIConfigurationError

router = APIRouter(prefix="/api/quiz", tags=["Quiz"])
ai_service = AIService()

@router.post("/validate-topic", response_model=TopicValidateResponse)
def validate_topic_endpoint(req: TopicValidateRequest):
    """
    Validates whether a user-submitted topic is a genuine environmental/sustainability topic,
    rejecting gibberish, filler text ('lorem ipsum'), or unrelated topics.
    """
    try:
        is_valid, reason = validate_environmental_topic(req.topic)
        return TopicValidateResponse(is_valid=is_valid, reason=reason)
    except AIConfigurationError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )

@router.post("/generate", response_model=QuizResponse)
def generate_quiz(req: QuizRequest):
    try:
        is_valid, reason = validate_environmental_topic(req.topic)
    except AIConfigurationError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=str(e)
        )

    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=reason or f"'{req.topic}' is not a valid environmental or sustainability topic."
        )

    try:
        return ai_service.generate_quiz(
            topic=req.topic,
            difficulty=req.difficulty,
            question_count=req.question_count,
            learning_goal=req.learning_goal or "Sustainability",
            target_audience=req.target_audience or "teens"
        )
    except AIConfigurationError as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
