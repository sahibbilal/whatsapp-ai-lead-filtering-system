"""
Welcome message handler
"""
from conversation.response_templates import ResponseTemplates
from conversation.states import ConversationFlowState, ConversationContext
from whatsapp.api_client import WhatsAppAPIClient
import logging

logger = logging.getLogger(__name__)


class WelcomeHandler:
    """Handles welcome message flow"""
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
    
    async def send_welcome(self, phone_number: str) -> bool:
        """
        Send welcome message to user
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            message = self.templates.welcome_message()
            response = self.whatsapp_client.send_text_message(
                to=phone_number,
                message=message
            )
            
            if response.get("messages"):
                logger.info(f"Welcome message sent to {phone_number}")
                return True
            else:
                logger.error(f"Failed to send welcome message to {phone_number}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending welcome message: {e}", exc_info=True)
            return False
    
    def update_context(self, context: ConversationContext) -> ConversationContext:
        """
        Update conversation context after welcome message
        
        Args:
            context: Current conversation context
            
        Returns:
            Updated context with state changed to WELCOME
        """
        context.state = ConversationFlowState.WELCOME
        return context
