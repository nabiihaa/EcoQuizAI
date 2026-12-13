from abc import ABC, abstractmethod
from schemas.quiz import QuizResponse

class BaseAIProvider(ABC):
    @abstractmethod
    def generate_quiz(self, topic: str, difficulty: str = "beginner", question_count: int = 5, learning_goal: str = "General Awareness", target_audience: str = "teens") -> QuizResponse:
        pass
