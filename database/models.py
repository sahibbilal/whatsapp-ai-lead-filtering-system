"""
Database models for WhatsApp AI Lead Filtering System
"""
from sqlalchemy import Column, Integer, String, Float, DateTime, Boolean, Text, ForeignKey, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime
import enum
from database.connection import Base


class LeadStatus(str, enum.Enum):
    """Lead status enumeration"""
    COLD = "cold"
    WARM = "warm"
    HOT = "hot"
    CONTACTED = "contacted"
    QUALIFIED = "qualified"
    CONVERTED = "converted"
    LOST = "lost"


class ConversationState(str, enum.Enum):
    """Conversation state enumeration"""
    INITIAL = "initial"
    WELCOME = "welcome"
    INTENT_QUALIFICATION = "intent_qualification"
    BUDGET_QUALIFICATION = "budget_qualification"
    TIMELINE_QUALIFICATION = "timeline_qualification"
    AUTHORITY_QUALIFICATION = "authority_qualification"
    COMPLETED = "completed"
    HANDED_OFF = "handed_off"


class Lead(Base):
    """Lead model - stores qualified lead information"""
    __tablename__ = "leads"
    
    id = Column(Integer, primary_key=True, index=True)
    phone_number = Column(String(20), unique=True, index=True, nullable=False)
    name = Column(String(255), nullable=True)
    email = Column(String(255), nullable=True)
    
    # Qualification data
    requirement_clarity_score = Column(Integer, default=0)
    budget_selected = Column(String(100), nullable=True)
    budget_score = Column(Integer, default=0)
    timeline_selected = Column(String(100), nullable=True)
    timeline_score = Column(Integer, default=0)
    decision_authority = Column(Boolean, default=False)
    authority_score = Column(Integer, default=0)
    
    # Lead scoring
    total_score = Column(Integer, default=0, index=True)
    status = Column(Enum(LeadStatus), default=LeadStatus.COLD, index=True)
    
    # Agent assignment
    assigned_agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True)
    assigned_at = Column(DateTime, nullable=True)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    last_contacted_at = Column(DateTime, nullable=True)
    
    # Relationships
    conversations = relationship("Conversation", back_populates="lead")
    qualification_responses = relationship("QualificationResponse", back_populates="lead")
    agent = relationship("Agent", back_populates="leads")
    
    def __repr__(self):
        return f"<Lead(id={self.id}, phone={self.phone_number}, score={self.total_score}, status={self.status})>"


class Conversation(Base):
    """Conversation model - stores message history"""
    __tablename__ = "conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    phone_number = Column(String(20), index=True, nullable=False)
    
    # Message data
    message_id = Column(String(255), unique=True, nullable=False)
    message_type = Column(String(50), nullable=False)  # text, button, etc.
    direction = Column(String(20), nullable=False)  # inbound, outbound
    content = Column(Text, nullable=False)
    timestamp = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Conversation state
    state = Column(Enum(ConversationState), default=ConversationState.INITIAL, index=True)
    
    # Relationships
    lead = relationship("Lead", back_populates="conversations")
    
    def __repr__(self):
        return f"<Conversation(id={self.id}, lead_id={self.lead_id}, state={self.state})>"


class QualificationResponse(Base):
    """Qualification response model - stores user responses to qualification questions"""
    __tablename__ = "qualification_responses"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    
    # Response data
    question_type = Column(String(50), nullable=False)  # intent, budget, timeline, authority
    question_text = Column(Text, nullable=False)
    response_text = Column(Text, nullable=False)
    score = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    # Relationships
    lead = relationship("Lead", back_populates="qualification_responses")
    
    def __repr__(self):
        return f"<QualificationResponse(id={self.id}, lead_id={self.lead_id}, type={self.question_type})>"


class Agent(Base):
    """Agent model - stores human agent information"""
    __tablename__ = "agents"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, nullable=False)
    phone = Column(String(20), nullable=True)
    
    # Agent status
    is_active = Column(Boolean, default=True, index=True)
    is_available = Column(Boolean, default=True, index=True)
    current_conversations = Column(Integer, default=0)
    max_conversations = Column(Integer, default=5)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    last_active_at = Column(DateTime, nullable=True)
    
    # Relationships
    leads = relationship("Lead", back_populates="agent")
    
    def __repr__(self):
        return f"<Agent(id={self.id}, name={self.name}, available={self.is_available})>"


class AgentAssignment(Base):
    """Agent assignment model - tracks lead assignments to agents"""
    __tablename__ = "agent_assignments"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=False, index=True)
    
    # Assignment data
    assigned_at = Column(DateTime, server_default=func.now(), nullable=False)
    status = Column(String(50), default="pending")  # pending, accepted, completed, rejected
    notes = Column(Text, nullable=True)
    
    def __repr__(self):
        return f"<AgentAssignment(id={self.id}, lead_id={self.lead_id}, agent_id={self.agent_id})>"


class CallRecord(Base):
    """Call record model - tracks call history and follow-ups"""
    __tablename__ = "call_records"
    
    id = Column(Integer, primary_key=True, index=True)
    lead_id = Column(Integer, ForeignKey("leads.id"), nullable=False, index=True)
    agent_id = Column(Integer, ForeignKey("agents.id"), nullable=True, index=True)
    
    # Call data
    call_type = Column(String(50), nullable=False)  # inbound, outbound, followup
    duration_seconds = Column(Integer, nullable=True)
    outcome = Column(String(50), nullable=True)  # answered, missed, voicemail, busy
    notes = Column(Text, nullable=True)
    
    # Follow-up
    followup_required = Column(Boolean, default=False)
    followup_date = Column(DateTime, nullable=True)
    followup_completed = Column(Boolean, default=False)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<CallRecord(id={self.id}, lead_id={self.lead_id}, type={self.call_type})>"


class Setting(Base):
    """Settings model - stores application configuration in database"""
    __tablename__ = "settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(255), unique=True, nullable=False, index=True)
    value = Column(Text, nullable=True)
    category = Column(String(100), nullable=True, index=True)  # whatsapp, openai, scoring, etc.
    description = Column(Text, nullable=True)
    is_sensitive = Column(Boolean, default=False)  # For password/secret fields
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now(), nullable=False)
    
    def __repr__(self):
        return f"<Setting(key={self.key}, category={self.category})>"
