"""
Decision authority qualification handler
"""
from conversation.response_templates import ResponseTemplates
from conversation.states import ConversationFlowState, ConversationContext
from whatsapp.api_client import WhatsAppAPIClient
import logging

logger = logging.getLogger(__name__)


class AuthorityQualifier:
    """Handles decision authority qualification"""
    
    # Authority score mapping
    AUTHORITY_SCORES = {
        "authority_yes": 25,      # Yes, I make decisions
        "authority_no": 5,         # No, I need approval
        "authority_partial": 15,  # Partially
    }
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
    
    async def ask_authority(self, phone_number: str) -> bool:
        """
        Ask decision authority question with interactive buttons
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            body_text = self.templates.authority_question()
            buttons = self.templates.authority_options()
            
            response = self.whatsapp_client.send_interactive_message(
                to=phone_number,
                header_text=None,
                body_text=body_text,
                footer_text=None,
                buttons=buttons
            )
            
            if response.get("messages"):
                logger.info(f"Authority question sent to {phone_number}")
                return True
            else:
                logger.error(f"Failed to send authority question to {phone_number}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error asking authority question: {e}", exc_info=True)
            return False
    
    def process_authority_response(self, response_id: str) -> tuple[str, int, bool]:
        """
        Process authority selection response
        
        Args:
            response_id: Button ID from user's response
            
        Returns:
            Tuple of (authority_text, score, has_authority)
        """
        authority_text = {
            "authority_yes": "Yes, I make decisions",
            "authority_no": "No, I need approval",
            "authority_partial": "Partially"
        }.get(response_id, "Not specified")
        
        score = self.AUTHORITY_SCORES.get(response_id, 0)
        has_authority = response_id == "authority_yes"
        
        return authority_text, score, has_authority
    
    def update_context(self, context: ConversationContext, authority_response: str, score: int, has_authority: bool) -> ConversationContext:
        """
        Update conversation context with authority qualification results
        
        Args:
            context: Current conversation context
            authority_response: User's authority selection
            score: Authority score (0-25)
            has_authority: Boolean indicating if user has decision authority
            
        Returns:
            Updated context
        """
        context.authority_response = authority_response
        context.authority_score = score
        context.state = ConversationFlowState.COMPLETED
        
        # Calculate total score
        context.total_score = (
            context.requirement_clarity_score +
            context.budget_score +
            context.timeline_score +
            context.authority_score
        )
        
        return context
