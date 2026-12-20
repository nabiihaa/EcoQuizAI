import os
import logging
from providers.groq import GroqProvider
from providers.mock_provider import MockProvider
from schemas.quiz import QuizResponse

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

        logger.info("Generating quiz using Groq provider")
        return self.groq_provider.generate_quiz(topic, difficulty, question_count, learning_goal, target_audience)
