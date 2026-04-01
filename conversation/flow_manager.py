"""
Main conversation flow manager - orchestrates the entire conversation flow
"""
from typing import Optional, Dict, Any
import logging
from datetime import datetime

from conversation.states import ConversationFlowState, ConversationContext
from conversation.welcome import WelcomeHandler
from conversation.intent import IntentQualifier
from conversation.budget import BudgetQualifier
from conversation.timeline import TimelineQualifier
from conversation.authority import AuthorityQualifier
from conversation.response_templates import ResponseTemplates
from database.connection import get_db
from database.models import Lead, Conversation, ConversationState, LeadStatus
from scoring.engine import LeadScoringEngine
from scoring.routing import LeadRouter
from integrations.sync_service import SyncService
from sqlalchemy.orm import Session

logger = logging.getLogger(__name__)


class ConversationFlowManager:
    """Manages the complete conversation flow"""
    
    def __init__(self):
        self.welcome_handler = WelcomeHandler()
        self.intent_qualifier = IntentQualifier()
        self.budget_qualifier = BudgetQualifier()
        self.timeline_qualifier = TimelineQualifier()
        self.authority_qualifier = AuthorityQualifier()
        self.templates = ResponseTemplates()
        self.scoring_engine = LeadScoringEngine()
        self.router = LeadRouter()
        self.sync_service = SyncService()
        
        # In-memory context storage (in production, use Redis or database)
        self.contexts: Dict[str, ConversationContext] = {}
    
    def get_context(self, phone_number: str) -> ConversationContext:
        """
        Get or create conversation context for a phone number
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            ConversationContext object
        """
        if phone_number not in self.contexts:
            self.contexts[phone_number] = ConversationContext(phone_number)
        return self.contexts[phone_number]
    
    async def handle_message(
        self,
        phone_number: str,
        message_text: str,
        message_id: str,
        message_type: str = "text",
        button_id: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Handle incoming message and progress conversation flow
        
        Args:
            phone_number: User's WhatsApp phone number
            message_text: Message text content
            message_id: WhatsApp message ID
            message_type: Type of message (text, interactive, etc.)
            button_id: Button ID if interactive message
            
        Returns:
            Dictionary with response information
        """
        try:
            context = self.get_context(phone_number)
            
            # Save message to database
            await self._save_message(phone_number, message_id, message_text, "inbound", context.state)
            
            # Route based on current state
            if context.state == ConversationFlowState.INITIAL:
                return await self._handle_initial_state(context, phone_number)
            
            elif context.state == ConversationFlowState.WELCOME:
                return await self._handle_welcome_state(context, phone_number, message_text)
            
            elif context.state == ConversationFlowState.INTENT_QUALIFICATION:
                return await self._handle_intent_state(context, phone_number, message_text)
            
            elif context.state == ConversationFlowState.BUDGET_QUALIFICATION:
                return await self._handle_budget_state(context, phone_number, button_id or message_text)
            
            elif context.state == ConversationFlowState.TIMELINE_QUALIFICATION:
                return await self._handle_timeline_state(context, phone_number, button_id or message_text)
            
            elif context.state == ConversationFlowState.AUTHORITY_QUALIFICATION:
                return await self._handle_authority_state(context, phone_number, button_id or message_text)
            
            elif context.state == ConversationFlowState.COMPLETED:
                return await self._handle_completed_state(context, phone_number, message_text)
            
            else:
                logger.warning(f"Unknown state: {context.state}")
                return {"status": "error", "message": "Unknown conversation state"}
                
        except Exception as e:
            logger.error(f"Error handling message: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
    
    async def _handle_initial_state(self, context: ConversationContext, phone_number: str) -> Dict[str, Any]:
        """Handle initial state - send welcome message"""
        success = await self.welcome_handler.send_welcome(phone_number)
        if success:
            context = self.welcome_handler.update_context(context)
            return {"status": "success", "next_state": context.state.value}
        return {"status": "error", "message": "Failed to send welcome message"}
    
    async def _handle_welcome_state(self, context: ConversationContext, phone_number: str, message_text: str) -> Dict[str, Any]:
        """Handle welcome state - ask intent question"""
        success = await self.intent_qualifier.ask_intent(phone_number)
        if success:
            context.state = ConversationFlowState.INTENT_QUALIFICATION
            return {"status": "success", "next_state": context.state.value}
        return {"status": "error", "message": "Failed to send intent question"}
    
    async def _handle_intent_state(self, context: ConversationContext, phone_number: str, message_text: str) -> Dict[str, Any]:
        """Handle intent qualification - analyze and move to budget"""
        # Analyze intent using AI
        intent_analysis = await self.intent_qualifier.analyze_intent(message_text)
        
        # Update context
        context = self.intent_qualifier.update_context(
            context,
            message_text,
            intent_analysis.get("requirement_clarity", 0)
        )
        
        # Ask budget question
        success = await self.budget_qualifier.ask_budget(phone_number)
        if success:
            return {"status": "success", "next_state": context.state.value, "intent_analysis": intent_analysis}
        return {"status": "error", "message": "Failed to send budget question"}
    
    async def _handle_budget_state(self, context: ConversationContext, phone_number: str, response: str) -> Dict[str, Any]:
        """Handle budget qualification - process response and move to timeline"""
        budget_text, score = self.budget_qualifier.process_budget_response(response)
        context = self.budget_qualifier.update_context(context, budget_text, score)
        
        # Ask timeline question
        success = await self.timeline_qualifier.ask_timeline(phone_number)
        if success:
            return {"status": "success", "next_state": context.state.value}
        return {"status": "error", "message": "Failed to send timeline question"}
    
    async def _handle_timeline_state(self, context: ConversationContext, phone_number: str, response: str) -> Dict[str, Any]:
        """Handle timeline qualification - process response and move to authority"""
        timeline_text, score = self.timeline_qualifier.process_timeline_response(response)
        context = self.timeline_qualifier.update_context(context, timeline_text, score)
        
        # Ask authority question
        success = await self.authority_qualifier.ask_authority(phone_number)
        if success:
            return {"status": "success", "next_state": context.state.value}
        return {"status": "error", "message": "Failed to send authority question"}
    
    async def _handle_authority_state(self, context: ConversationContext, phone_number: str, response: str) -> Dict[str, Any]:
        """Handle authority qualification - complete scoring and save lead"""
        authority_text, score, has_authority = self.authority_qualifier.process_authority_response(response)
        context = self.authority_qualifier.update_context(context, authority_text, score, has_authority)
        
        # Save lead to database
        lead = await self._save_lead(context, phone_number)
        context.lead_id = lead.id if lead else None
        
        # Route lead based on score
        db = next(get_db())
        routing_result = await self.router.route_lead(lead, db)
        
        # Sync lead to Google Sheets
        try:
            self.sync_service.sync_lead(lead.id)
        except Exception as e:
            logger.warning(f"Failed to sync lead to Google Sheets: {e}")
        
        # Send appropriate message based on routing
        from whatsapp.api_client import WhatsAppAPIClient
        whatsapp_client = WhatsAppAPIClient()
        
        if routing_result["category"] == "hot":
            message = self.templates.hot_lead_message()
        elif routing_result["category"] == "warm":
            message = self.templates.warm_lead_message()
        else:
            message = self.templates.cold_lead_message()
        
        whatsapp_client.send_text_message(phone_number, message)
        
        return {
            "status": "success",
            "next_state": context.state.value,
            "total_score": context.total_score,
            "lead_id": context.lead_id,
            "category": routing_result["category"],
            "routing_action": routing_result["action"]
        }
    
    async def _handle_completed_state(self, context: ConversationContext, phone_number: str, message_text: str) -> Dict[str, Any]:
        """Handle completed state - lead already qualified"""
        return {
            "status": "completed",
            "message": "Conversation already completed",
            "lead_id": context.lead_id
        }
    
    async def _save_message(
        self,
        phone_number: str,
        message_id: str,
        content: str,
        direction: str,
        state: ConversationFlowState
    ):
        """Save message to database"""
        try:
            db = next(get_db())
            conversation = Conversation(
                phone_number=phone_number,
                message_id=message_id,
                message_type="text",
                direction=direction,
                content=content,
                state=ConversationState(state.value)
            )
            db.add(conversation)
            db.commit()
        except Exception as e:
            logger.error(f"Error saving message: {e}", exc_info=True)
    
    async def _save_lead(self, context: ConversationContext, phone_number: str) -> Optional[Lead]:
        """Save lead to database"""
        try:
            db = next(get_db())
            
            # Determine lead status based on score
            if context.total_score >= 75:
                status = LeadStatus.HOT
            elif context.total_score >= 50:
                status = LeadStatus.WARM
            else:
                status = LeadStatus.COLD
            
            # Check if lead already exists
            existing_lead = db.query(Lead).filter(Lead.phone_number == phone_number).first()
            
            if existing_lead:
                # Update existing lead
                existing_lead.requirement_clarity_score = context.requirement_clarity_score
                existing_lead.budget_selected = context.budget_response
                existing_lead.budget_score = context.budget_score
                existing_lead.timeline_selected = context.timeline_response
                existing_lead.timeline_score = context.timeline_score
                existing_lead.decision_authority = context.authority_response == "Yes, I make decisions"
                existing_lead.authority_score = context.authority_score
                existing_lead.total_score = context.total_score
                existing_lead.status = status
                existing_lead.updated_at = datetime.utcnow()
                lead = existing_lead
            else:
                # Create new lead
                lead = Lead(
                    phone_number=phone_number,
                    requirement_clarity_score=context.requirement_clarity_score,
                    budget_selected=context.budget_response,
                    budget_score=context.budget_score,
                    timeline_selected=context.timeline_response,
                    timeline_score=context.timeline_score,
                    decision_authority=context.authority_response == "Yes, I make decisions",
                    authority_score=context.authority_score,
                    total_score=context.total_score,
                    status=status
                )
                db.add(lead)
            
            db.commit()
            db.refresh(lead)
            
            logger.info(f"Lead saved: {lead.id}, score: {lead.total_score}, status: {lead.status}")
            return lead
            
        except Exception as e:
            logger.error(f"Error saving lead: {e}", exc_info=True)
            return None
