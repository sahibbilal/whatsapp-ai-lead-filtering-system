"""
Conversation repository - CRUD operations for conversations
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc
from database.models import Conversation, ConversationState, Lead
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class ConversationRepository:
    """Repository for conversation data operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, conversation_data: Dict[str, Any]) -> Conversation:
        """
        Create a new conversation entry
        
        Args:
            conversation_data: Dictionary with conversation data
            
        Returns:
            Created Conversation object
        """
        conversation = Conversation(**conversation_data)
        self.db.add(conversation)
        self.db.commit()
        self.db.refresh(conversation)
        logger.info(f"Created conversation: {conversation.id}")
        return conversation
    
    def get_by_id(self, conversation_id: int) -> Optional[Conversation]:
        """Get conversation by ID"""
        return self.db.query(Conversation).filter(Conversation.id == conversation_id).first()
    
    def get_by_message_id(self, message_id: str) -> Optional[Conversation]:
        """Get conversation by WhatsApp message ID"""
        return self.db.query(Conversation).filter(Conversation.message_id == message_id).first()
    
    def get_by_phone(
        self,
        phone_number: str,
        limit: int = 50,
        order_by: str = "desc"
    ) -> List[Conversation]:
        """
        Get conversations by phone number
        
        Args:
            phone_number: Phone number
            limit: Maximum number of conversations to return
            order_by: Order by timestamp (asc or desc)
            
        Returns:
            List of Conversation objects
        """
        query = self.db.query(Conversation).filter(Conversation.phone_number == phone_number)
        
        if order_by == "desc":
            query = query.order_by(desc(Conversation.timestamp))
        else:
            query = query.order_by(Conversation.timestamp)
        
        return query.limit(limit).all()
    
    def get_by_lead_id(
        self,
        lead_id: int,
        limit: int = 50
    ) -> List[Conversation]:
        """Get conversations by lead ID"""
        return self.db.query(Conversation).filter(
            Conversation.lead_id == lead_id
        ).order_by(desc(Conversation.timestamp)).limit(limit).all()
    
    def get_conversation_history(
        self,
        phone_number: str,
        limit: int = 50
    ) -> List[Dict[str, Any]]:
        """
        Get formatted conversation history
        
        Args:
            phone_number: Phone number
            limit: Maximum number of messages to return
            
        Returns:
            List of conversation dictionaries
        """
        conversations = self.get_by_phone(phone_number, limit)
        
        return [
            {
                "id": conv.id,
                "message_id": conv.message_id,
                "direction": conv.direction,
                "content": conv.content,
                "timestamp": conv.timestamp.isoformat(),
                "state": conv.state.value
            }
            for conv in conversations
        ]
    
    def get_recent_conversations(
        self,
        hours: int = 24,
        limit: int = 100
    ) -> List[Conversation]:
        """
        Get recent conversations within specified hours
        
        Args:
            hours: Number of hours to look back
            limit: Maximum number of conversations to return
            
        Returns:
            List of Conversation objects
        """
        from datetime import timedelta
        cutoff_time = datetime.utcnow() - timedelta(hours=hours)
        
        return self.db.query(Conversation).filter(
            Conversation.timestamp >= cutoff_time
        ).order_by(desc(Conversation.timestamp)).limit(limit).all()
    
    def count_by_state(self) -> Dict[str, int]:
        """Get count of conversations by state"""
        counts = {}
        for state in ConversationState:
            count = self.db.query(Conversation).filter(Conversation.state == state).count()
            counts[state.value] = count
        return counts
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get conversation statistics"""
        total = self.db.query(Conversation).count()
        state_counts = self.count_by_state()
        
        inbound_count = self.db.query(Conversation).filter(
            Conversation.direction == "inbound"
        ).count()
        
        outbound_count = self.db.query(Conversation).filter(
            Conversation.direction == "outbound"
        ).count()
        
        return {
            "total_conversations": total,
            "inbound_count": inbound_count,
            "outbound_count": outbound_count,
            "state_breakdown": state_counts
        }
