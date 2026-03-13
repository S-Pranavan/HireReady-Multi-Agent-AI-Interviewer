"""
Pydantic schemas for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict
from datetime import datetime
from enum import Enum


class JobRole(str, Enum):
    """Supported job roles"""
    SOFTWARE_ENGINEER = "software_engineer"
    DATA_ANALYST = "data_analyst"
    FRONTEND_ENGINEER = "frontend_engineer"
    BACKEND_ENGINEER = "backend_engineer"
    DEVOPS_ENGINEER = "devops_engineer"
    DATA_SCIENTIST = "data_scientist"
    ML_ENGINEER = "ml_engineer"
    QA_ENGINEER = "qa_engineer"


class ExperienceLevel(str, Enum):
    """Experience levels"""
    INTERN = "intern"
    JUNIOR = "junior"
    MID_LEVEL = "mid_level"
    SENIOR = "senior"


class IntentType(str, Enum):
    """Intent classification types"""
    ANSWER = "answer"
    DOUBT = "doubt"
    FINISH = "finish"


# Request Schemas
class CVUploadRequest(BaseModel):
    cv_text: str = Field(..., min_length=100, description="CV text content")
    target_role: JobRole
    experience_level: Optional[ExperienceLevel] = ExperienceLevel.JUNIOR


class StartInterviewRequest(BaseModel):
    candidate_id: str
    target_role: JobRole
    experience_level: Optional[ExperienceLevel] = ExperienceLevel.JUNIOR


class AnswerSubmissionRequest(BaseModel):
    session_token: str
    question_id: str
    answer_text: str
    is_audio: bool = False
    metadata: Optional[Dict] = None


# Response Schemas
class CVUploadResponse(BaseModel):
    candidate_id: str
    session_token: str
    message: str
    pii_detected: bool
    pii_count: Dict[str, int]


class Question(BaseModel):
    question_id: str
    question_text: str
    difficulty: str
    current_question_number: int
    total_questions: int


class QuestionResponse(BaseModel):
    question: Question
    session_token: str
    progress_percentage: float


class AnswerFeedback(BaseModel):
    grade: int = Field(..., ge=0, le=10)
    feedback: str
    is_correct: bool
    explanation: Optional[str] = None
    learning_resources: Optional[List[str]] = None


class AnswerResponse(BaseModel):
    feedback: AnswerFeedback
    next_question: Optional[Question] = None
    interview_completed: bool = False
    learning_content: Optional[Dict] = None  # Educational content for low scores


class GapAnalysis(BaseModel):
    skill: str
    current_score: float
    expected_score: float
    gap: float
    priority: str  # high, medium, low


class JobReadinessReport(BaseModel):
    candidate_id: str
    target_role: str
    experience_level: str
    overall_score: float
    total_questions: int
    scores: List[int]
    strengths: List[str]
    weaknesses: List[str]
    gap_analysis: List[GapAnalysis]
    learning_recommendations: List[Dict[str, str]]
    is_ready: bool
    generated_at: datetime


# Internal State Schemas
class InterviewSession(BaseModel):
    session_id: str
    candidate_id: str
    target_role: JobRole
    experience_level: ExperienceLevel
    current_question_index: int = 0
    questions: List[str] = []
    answers: List[str] = []
    scores: List[int] = []
    status: str = "active"  # active, completed, abandoned
    is_gathering_info: bool = False # If true, AI is asking about background
    created_at: datetime = Field(default_factory=datetime.now)
