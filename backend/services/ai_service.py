import os
import logging
from providers.groq import GroqProvider
from providers.mock_provider import MockProvider
from schemas.quiz import QuizResponse
from utils.groq_client import get_groq_api_key
from utils.validation import AIConfigurationError

logger = logging.getLogger(__name__)


class AIService:
    def __init__(self):
        self.groq_provider = GroqProvider()
        self.mock_provider = MockProvider()

    def generate_quiz(self, topic: str, difficulty: str = "beginner", question_count: int = 5, learning_goal: str = "General Awareness", target_audience: str = "teens") -> QuizResponse:
        provider_mode = os.getenv("AI_PROVIDER", "groq").strip().lower()
        if provider_mode == "mock":
            logger.info("AI_PROVIDER=mock explicitly configured. Using MockProvider.")
            return self.mock_provider.generate_quiz(topic, difficulty, question_count, learning_goal, target_audience)

        api_key = get_groq_api_key()
        if not api_key:
            raise AIConfigurationError(
                "Groq API key is missing or still set to placeholder in backend/.env. Please add a valid GROQ_API_KEY so EcoQuizAI can generate dynamic questions."
            )

        logger.info(f"Generating quiz using Groq provider for topic: '{topic}' (Audience: {target_audience})")
        return self.groq_provider.generate_quiz(topic, difficulty, question_count, learning_goal, target_audience)
