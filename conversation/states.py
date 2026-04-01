"""
Conversation state definitions and state machine
"""
from enum import Enum
from typing import Optional, Dict, Any
from database.models import ConversationState


class ConversationFlowState(str, Enum):
    """Conversation flow states"""
    INITIAL = "initial"
    WELCOME = "welcome"
    INTENT_QUALIFICATION = "intent_qualification"
    BUDGET_QUALIFICATION = "budget_qualification"
    TIMELINE_QUALIFICATION = "timeline_qualification"
    AUTHORITY_QUALIFICATION = "authority_qualification"
    COMPLETED = "completed"
    HANDED_OFF = "handed_off"


class ConversationContext:
    """Stores conversation context and state"""
    
    def __init__(self, phone_number: str):
        self.phone_number = phone_number
        self.state = ConversationFlowState.INITIAL
        self.lead_id: Optional[int] = None
        
        # Qualification responses
        self.intent_response: Optional[str] = None
        self.budget_response: Optional[str] = None
        self.timeline_response: Optional[str] = None
        self.authority_response: Optional[str] = None
        
        # Scores
        self.requirement_clarity_score: int = 0
        self.budget_score: int = 0
        self.timeline_score: int = 0
        self.authority_score: int = 0
        self.total_score: int = 0
        
        # Metadata
        self.message_history: list = []
        self.created_at: Optional[str] = None
        self.last_activity: Optional[str] = None
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert context to dictionary"""
        return {
            "phone_number": self.phone_number,
            "state": self.state.value,
            "lead_id": self.lead_id,
            "intent_response": self.intent_response,
            "budget_response": self.budget_response,
            "timeline_response": self.timeline_response,
            "authority_response": self.authority_response,
            "requirement_clarity_score": self.requirement_clarity_score,
            "budget_score": self.budget_score,
            "timeline_score": self.timeline_score,
            "authority_score": self.authority_score,
            "total_score": self.total_score,
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "ConversationContext":
        """Create context from dictionary"""
        context = cls(data["phone_number"])
        context.state = ConversationFlowState(data.get("state", "initial"))
        context.lead_id = data.get("lead_id")
        context.intent_response = data.get("intent_response")
        context.budget_response = data.get("budget_response")
        context.timeline_response = data.get("timeline_response")
        context.authority_response = data.get("authority_response")
        context.requirement_clarity_score = data.get("requirement_clarity_score", 0)
        context.budget_score = data.get("budget_score", 0)
        context.timeline_score = data.get("timeline_score", 0)
        context.authority_score = data.get("authority_score", 0)
        context.total_score = data.get("total_score", 0)
        return context
