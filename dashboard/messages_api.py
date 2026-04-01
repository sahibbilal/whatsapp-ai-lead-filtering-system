"""
Messages/Conversations API endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from database.connection import get_db
from database.conversation_repository import ConversationRepository
from database.lead_repository import LeadRepository
from database.models import LeadStatus
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/messages", tags=["messages"])


@router.get("")
async def get_messages(
    status: Optional[str] = Query(None, description="Filter by lead status (hot, warm, cold)"),
    phone_number: Optional[str] = Query(None, description="Filter by phone number"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get messages/conversations with optional filters"""
    conv_repo = ConversationRepository(db)
    lead_repo = LeadRepository(db)
    
    # Get leads by status if filter provided
    lead_ids = None
    if status:
        try:
            lead_status = LeadStatus(status.lower())
            leads = lead_repo.get_by_status(lead_status, limit=10000)
            lead_ids = [lead.id for lead in leads]
            if not lead_ids:
                return {"messages": [], "total": 0, "pagination": {"skip": skip, "limit": limit}}
        except ValueError:
            return {"error": f"Invalid status: {status}. Must be hot, warm, or cold"}
    
    # Get conversations
    if phone_number:
        conversations = conv_repo.get_by_phone(phone_number, limit=limit)
    elif lead_ids:
        # Filter by lead IDs
        from database.models import Conversation
        query = db.query(Conversation)
        if lead_ids:
            query = query.filter(Conversation.lead_id.in_(lead_ids))
        conversations = query.order_by(Conversation.timestamp.desc()).offset(skip).limit(limit).all()
    else:
        conversations = conv_repo.get_recent_conversations(hours=24*30, limit=limit)
    
    # Get lead info for each conversation
    messages = []
    for conv in conversations:
        lead = lead_repo.get_by_id(conv.lead_id) if conv.lead_id else None
        messages.append({
            "id": conv.id,
            "message_id": conv.message_id,
            "phone_number": conv.phone_number,
            "lead_id": conv.lead_id,
            "lead_status": lead.status.value if lead and lead.status else None,
            "lead_score": lead.total_score if lead else None,
            "direction": conv.direction,
            "content": conv.content,
            "message_type": conv.message_type,
            "state": conv.state.value if conv.state else None,
            "timestamp": conv.timestamp.isoformat() if conv.timestamp else None
        })
    
    return {
        "messages": messages,
        "total": len(messages),
        "pagination": {"skip": skip, "limit": limit}
    }


@router.get("/conversation/{phone_number}")
async def get_conversation_history(
    phone_number: str,
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db)
):
    """Get full conversation history for a phone number"""
    conv_repo = ConversationRepository(db)
    history = conv_repo.get_conversation_history(phone_number, limit)
    
    return {
        "phone_number": phone_number,
        "conversation_history": history,
        "total_messages": len(history)
    }
