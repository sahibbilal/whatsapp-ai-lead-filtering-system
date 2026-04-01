"""
Human takeover handler - manages handoff from AI to human agent
"""
from typing import Optional, Dict, Any
from sqlalchemy.orm import Session
from database.models import Lead, Agent, ConversationState
from database.connection import get_db
from conversation.states import ConversationFlowState
from conversation.response_templates import ResponseTemplates
from whatsapp.api_client import WhatsAppAPIClient
from routing.agent_queue import AgentQueue
from routing.agent_manager import AgentManager
import logging

logger = logging.getLogger(__name__)


class HumanTakeoverHandler:
    """Handles human takeover for hot leads"""
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
    
    async def initiate_handoff(self, lead_id: int) -> Dict[str, Any]:
        """
        Initiate human takeover for a hot lead
        
        Args:
            lead_id: Lead ID to hand off
            
        Returns:
            Dictionary with handoff result
        """
        try:
            db = next(get_db())
            lead = db.query(Lead).filter(Lead.id == lead_id).first()
            
            if not lead:
                return {"status": "error", "message": "Lead not found"}
            
            # Check if lead is hot
            if lead.status.value != "hot":
                return {
                    "status": "error",
                    "message": f"Lead is not hot (status: {lead.status.value})"
                }
            
            # Try to assign to available agent
            queue = AgentQueue(db)
            agent_manager = AgentManager(db)
            
            available_agents = agent_manager.get_available_agents()
            
            if not available_agents:
                # No agents available, add to queue
                queue.add_to_queue(lead_id)
                return {
                    "status": "queued",
                    "message": "No agents available, lead added to queue",
                    "lead_id": lead_id
                }
            
            # Assign to first available agent
            assigned_lead = queue.assign_next_lead(available_agents[0].id)
            
            if assigned_lead:
                # Send handoff message to user
                await self._send_handoff_message(lead.phone_number, available_agents[0])
                
                # Update conversation state
                self._update_conversation_state(lead.phone_number, ConversationFlowState.HANDED_OFF)
                
                return {
                    "status": "success",
                    "message": "Lead handed off to agent",
                    "lead_id": lead_id,
                    "agent_id": available_agents[0].id,
                    "agent_name": available_agents[0].name
                }
            else:
                return {
                    "status": "error",
                    "message": "Failed to assign lead to agent"
                }
                
        except Exception as e:
            logger.error(f"Error initiating handoff: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
    
    async def _send_handoff_message(self, phone_number: str, agent: Agent):
        """
        Send handoff message to user
        
        Args:
            phone_number: User's phone number
            agent: Assigned agent
        """
        try:
            message = (
                f"👋 Great news! I'm connecting you with {agent.name}, "
                f"one of our specialists who can help you right away.\n\n"
                f"They'll be with you shortly! 😊"
            )
            
            self.whatsapp_client.send_text_message(phone_number, message)
            logger.info(f"Sent handoff message to {phone_number}")
            
        except Exception as e:
            logger.error(f"Error sending handoff message: {e}", exc_info=True)
    
    def _update_conversation_state(self, phone_number: str, state: ConversationFlowState):
        """
        Update conversation state in database
        
        Args:
            phone_number: User's phone number
            state: New conversation state
        """
        try:
            db = next(get_db())
            from database.models import Conversation
            
            # Update latest conversation state
            latest_conv = db.query(Conversation).filter(
                Conversation.phone_number == phone_number
            ).order_by(Conversation.timestamp.desc()).first()
            
            if latest_conv:
                latest_conv.state = ConversationState(state.value)
                db.commit()
                
        except Exception as e:
            logger.error(f"Error updating conversation state: {e}", exc_info=True)
    
    def transfer_conversation_context(self, lead_id: int, agent_id: int) -> Dict[str, Any]:
        """
        Transfer conversation context to agent
        
        Args:
            lead_id: Lead ID
            agent_id: Agent ID
            
        Returns:
            Dictionary with conversation context
        """
        try:
            db = next(get_db())
            lead = db.query(Lead).filter(Lead.id == lead_id).first()
            
            if not lead:
                return {"status": "error", "message": "Lead not found"}
            
            from database.conversation_repository import ConversationRepository
            conv_repo = ConversationRepository(db)
            
            # Get conversation history
            conversations = conv_repo.get_by_lead_id(lead_id, limit=50)
            
            context = {
                "lead_id": lead.id,
                "phone_number": lead.phone_number,
                "name": lead.name,
                "email": lead.email,
                "score": lead.total_score,
                "status": lead.status.value,
                "qualification": {
                    "requirement": lead.requirement_clarity_score,
                    "budget": lead.budget_selected,
                    "timeline": lead.timeline_selected,
                    "authority": lead.decision_authority
                },
                "conversation_history": [
                    {
                        "direction": conv.direction,
                        "content": conv.content,
                        "timestamp": conv.timestamp.isoformat()
                    }
                    for conv in conversations
                ]
            }
            
            logger.info(f"Transferred context for lead {lead_id} to agent {agent_id}")
            return {"status": "success", "context": context}
            
        except Exception as e:
            logger.error(f"Error transferring context: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
