"""
Budget qualification handler
"""
from conversation.response_templates import ResponseTemplates
from conversation.states import ConversationFlowState, ConversationContext
from whatsapp.api_client import WhatsAppAPIClient
import logging

logger = logging.getLogger(__name__)


class BudgetQualifier:
    """Handles budget qualification"""
    
    # Budget score mapping
    BUDGET_SCORES = {
        "budget_1": 5,   # Under $1,000
        "budget_2": 10,  # $1,000 - $5,000
        "budget_3": 15,  # $5,000 - $10,000
        "budget_4": 20,  # $10,000 - $25,000
        "budget_5": 25,  # $25,000+
        "budget_6": 0,   # Not sure yet
    }
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
    
    async def ask_budget(self, phone_number: str) -> bool:
        """
        Ask budget qualification question with interactive buttons
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            body_text = self.templates.budget_question()
            buttons = self.templates.budget_options()
            
            response = self.whatsapp_client.send_interactive_message(
                to=phone_number,
                header_text=None,
                body_text=body_text,
                footer_text=None,
                buttons=buttons
            )
            
            if response.get("messages"):
                logger.info(f"Budget question sent to {phone_number}")
                return True
            else:
                logger.error(f"Failed to send budget question to {phone_number}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error asking budget question: {e}", exc_info=True)
            return False
    
    def process_budget_response(self, response_id: str) -> tuple[str, int]:
        """
        Process budget selection response
        
        Args:
            response_id: Button ID from user's response
            
        Returns:
            Tuple of (budget_text, score)
        """
        budget_text = {
            "budget_1": "Under $1,000",
            "budget_2": "$1,000 - $5,000",
            "budget_3": "$5,000 - $10,000",
            "budget_4": "$10,000 - $25,000",
            "budget_5": "$25,000+",
            "budget_6": "Not sure yet"
        }.get(response_id, "Not specified")
        
        score = self.BUDGET_SCORES.get(response_id, 0)
        
        return budget_text, score
    
    def update_context(self, context: ConversationContext, budget_response: str, score: int) -> ConversationContext:
        """
        Update conversation context with budget qualification results
        
        Args:
            context: Current conversation context
            budget_response: User's budget selection
            score: Budget score (0-25)
            
        Returns:
            Updated context
        """
        context.budget_response = budget_response
        context.budget_score = score
        context.state = ConversationFlowState.TIMELINE_QUALIFICATION
        return context
