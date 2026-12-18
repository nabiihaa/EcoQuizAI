from pydantic import BaseModel, Field
from typing import List, Optional

class QuizRequest(BaseModel):
    topic: str = Field(default="Water Conservation", description="Environmental topic name")
    difficulty: str = Field(default="beginner", description="Difficulty level: beginner, intermediate, advanced")
    question_count: int = Field(default=5, ge=1, le=20, description="Number of questions (5, 10, 15, 20)")
    learning_goal: Optional[str] = Field(default="Sustainability", description="Learning goal permanently focused on Sustainability")
    target_audience: Optional[str] = Field(default="teens", description="Target age group: kids (8-12), teens (13-16), adults (16+)")

class TopicValidateRequest(BaseModel):
    topic: str = Field(..., description="Environmental topic to validate")

class TopicValidateResponse(BaseModel):
    is_valid: bool
    reason: Optional[str] = None

class Question(BaseModel):
    id: int
    question: str
    subtopic: Optional[str] = "General Knowledge"
    options: List[str]
    correctAnswer: str
    explanation: str

class QuizResponse(BaseModel):
    topic: str
    difficulty: str
    target_audience: Optional[str] = "teens"
    questions: List[Question]
