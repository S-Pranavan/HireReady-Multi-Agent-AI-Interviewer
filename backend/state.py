"""
Session state management for interview workflows.
"""
from typing import List, Dict, Optional
from datetime import datetime
from schemas import JobRole, ExperienceLevel, IntentType


class InterviewState:
    """
    Maintains the state of an interview session.
    Used by LangGraph to track progress through the interview flow.
    """
    
    def __init__(
        self,
        session_id: str,
        candidate_id: str,
        target_role: JobRole,
        experience_level: ExperienceLevel,
        is_gathering_info: bool = False
    ):
        self.session_id = session_id
        self.candidate_id = candidate_id
        self.target_role = target_role
        self.experience_level = experience_level
        self.is_gathering_info = is_gathering_info
        
        # Interview progress
        self.current_question_index: int = 0
        self.questions: List[Dict] = []  # List of question dicts
        self.answers: List[str] = []
        self.scores: List[int] = []
        self.feedbacks: List[str] = []
        
        # Flow control
        self.current_intent: IntentType = IntentType.ANSWER
        self.last_user_input: str = ""
        self.awaiting_clarification: bool = False
        self.clarification_provided: bool = False
        
        # CV context
        self.cv_summary: str = ""
        self.candidate_skills: List[str] = []
        self.gathering_turn_count: int = 0
        
        # Skill Gap Analysis (NEW)
        self.extracted_skills: List[str] = []  # Skills from CV or intake
        self.required_skills: List[str] = []  # Skills needed for role
        self.skill_gap: Dict = {}  # Calculated gap
        self.intake_phase_complete: bool = not is_gathering_info  # True if CV provided
        self.intake_questions_count: int = 0  # Separate counter for intake questions
        
        # Status
        self.status: str = "active"  # active, completed, abandoned
        self.created_at: datetime = datetime.now()
        self.updated_at: datetime = datetime.now()
    
    def add_question(self, question: Dict):
        """Add a new question to the session"""
        self.questions.append(question)
        self.updated_at = datetime.now()
    
    def add_answer(self, answer: str, score: int, feedback: str):
        """Record an answer with its grade and feedback"""
        self.answers.append(answer)
        self.scores.append(score)
        self.feedbacks.append(feedback)
        self.current_question_index += 1
        self.updated_at = datetime.now()
    
    def set_intent(self, intent: IntentType):
        """Update current user intent"""
        self.current_intent = intent
        self.updated_at = datetime.now()
    
    def get_current_question(self) -> Optional[Dict]:
        """Get the current question"""
        if self.current_question_index < len(self.questions):
            return self.questions[self.current_question_index]
        return None
    
    def is_complete(self) -> bool:
        """Check if interview is complete - only after all technical questions are done"""
        # Count technical questions answered (not just asked)
        technical_questions = [q for q in self.questions if q.get("type") == "technical"]
        technical_answers = len([s for i, s in enumerate(self.scores) 
                                 if i < len(self.questions) and self.questions[i].get("type") == "technical"])
        
        # Interview is complete when:
        # 1. Intake phase is complete AND
        # 2. At least 10 technical questions have been answered
        from config import MAX_QUESTIONS
        return self.intake_phase_complete and technical_answers >= MAX_QUESTIONS
    
    def get_average_score(self) -> float:
        """Calculate average score"""
        if not self.scores:
            return 0.0
        return sum(self.scores) / len(self.scores)
    
    def to_dict(self) -> Dict:
        """Convert state to dictionary for serialization"""
        return {
            "session_id": self.session_id,
            "candidate_id": self.candidate_id,
            "target_role": self.target_role.value,
            "experience_level": self.experience_level.value,
            "current_question_index": self.current_question_index,
            "questions": self.questions,
            "answers": self.answers,
            "scores": self.scores,
            "feedbacks": self.feedbacks,
            "current_intent": self.current_intent.value,
            "status": self.status,
            "extracted_skills": self.extracted_skills,
            "required_skills": self.required_skills,
            "skill_gap": self.skill_gap,
            "intake_phase_complete": self.intake_phase_complete,
            "intake_questions_count": self.intake_questions_count,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'InterviewState':
        """Create state from dictionary"""
        state = cls(
            session_id=data["session_id"],
            candidate_id=data["candidate_id"],
            target_role=JobRole(data["target_role"]),
            experience_level=ExperienceLevel(data["experience_level"])
        )
        state.current_question_index = data.get("current_question_index", 0)
        state.questions = data.get("questions", [])
        state.answers = data.get("answers", [])
        state.scores = data.get("scores", [])
        state.feedbacks = data.get("feedbacks", [])
        state.current_intent = IntentType(data.get("current_intent", "answer"))
        state.status = data.get("status", "active")
        return state
