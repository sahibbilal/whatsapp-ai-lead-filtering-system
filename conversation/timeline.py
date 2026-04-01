"""
Timeline qualification handler
"""
from conversation.response_templates import ResponseTemplates
from conversation.states import ConversationFlowState, ConversationContext
from whatsapp.api_client import WhatsAppAPIClient
import logging

logger = logging.getLogger(__name__)


class TimelineQualifier:
    """Handles timeline qualification"""
    
    # Timeline score mapping
    TIMELINE_SCORES = {
        "timeline_1": 25,  # Immediately (within 1 week)
        "timeline_2": 20,  # Soon (1-4 weeks)
        "timeline_3": 15,  # This month
        "timeline_4": 10,  # Next month
        "timeline_5": 5,   # In 2-3 months
        "timeline_6": 0,   # Just exploring
    }
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
    
    async def ask_timeline(self, phone_number: str) -> bool:
        """
        Ask timeline qualification question with interactive buttons
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            body_text = self.templates.timeline_question()
            buttons = self.templates.timeline_options()
            
            response = self.whatsapp_client.send_interactive_message(
                to=phone_number,
                header_text=None,
                body_text=body_text,
                footer_text=None,
                buttons=buttons
            )
            
            if response.get("messages"):
                logger.info(f"Timeline question sent to {phone_number}")
                return True
            else:
                logger.error(f"Failed to send timeline question to {phone_number}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error asking timeline question: {e}", exc_info=True)
            return False
    
    def process_timeline_response(self, response_id: str) -> tuple[str, int]:
        """
        Process timeline selection response
        
        Args:
            response_id: Button ID from user's response
            
        Returns:
            Tuple of (timeline_text, score)
        """
        timeline_text = {
            "timeline_1": "Immediately (within 1 week)",
            "timeline_2": "Soon (1-4 weeks)",
            "timeline_3": "This month",
            "timeline_4": "Next month",
            "timeline_5": "In 2-3 months",
            "timeline_6": "Just exploring"
        }.get(response_id, "Not specified")
        
        score = self.TIMELINE_SCORES.get(response_id, 0)
        
        return timeline_text, score
    
    def update_context(self, context: ConversationContext, timeline_response: str, score: int) -> ConversationContext:
        """
        Update conversation context with timeline qualification results
        
        Args:
            context: Current conversation context
            timeline_response: User's timeline selection
            score: Timeline score (0-25)
            
        Returns:
            Updated context
        """
        context.timeline_response = timeline_response
        context.timeline_score = score
        context.state = ConversationFlowState.AUTHORITY_QUALIFICATION
        return context
