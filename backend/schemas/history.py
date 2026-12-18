from pydantic import BaseModel, Field
from typing import List, Optional

class SaveResultRequest(BaseModel):
    topic: str = Field(..., min_length=1)
    score: int = Field(..., ge=0)
    total: int = Field(..., ge=1)
    percentage: int = Field(..., ge=0, le=100)

class QuizHistoryItem(BaseModel):
    id: str
    topic: str
    score: int
    total: int
    percentage: int
    completed_at: str

class TopicStat(BaseModel):
    topic: str
    score: int

class BadgeItem(BaseModel):
    id: str
    title: str
    icon: str
    description: str
    unlocked: bool

class DashboardStatsResponse(BaseModel):
    quizzes_taken: int
    average_score: int
    topics_explored: int
    strongest_topic: Optional[TopicStat] = None
    weakest_topic: Optional[TopicStat] = None
    recent_quizzes: List[QuizHistoryItem] = []
    badges: List[BadgeItem] = []
