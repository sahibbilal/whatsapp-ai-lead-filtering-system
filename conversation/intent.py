"""
Intent qualification logic using AI
"""
from openai import OpenAI
import config
import logging
from conversation.response_templates import ResponseTemplates
from conversation.states import ConversationFlowState, ConversationContext
from whatsapp.api_client import WhatsAppAPIClient

logger = logging.getLogger(__name__)


class IntentQualifier:
    """Handles intent detection and qualification using AI"""
    
    def __init__(self):
        self.openai_client = OpenAI(api_key=config.settings.OPENAI_API_KEY)
        self.whatsapp_client = WhatsAppAPIClient()
        self.templates = ResponseTemplates()
        self.model = config.settings.OPENAI_MODEL
    
    async def ask_intent(self, phone_number: str) -> bool:
        """
        Ask intent qualification question
        
        Args:
            phone_number: User's WhatsApp phone number
            
        Returns:
            True if message sent successfully, False otherwise
        """
        try:
            message = self.templates.intent_question()
            response = self.whatsapp_client.send_text_message(
                to=phone_number,
                message=message
            )
            
            if response.get("messages"):
                logger.info(f"Intent question sent to {phone_number}")
                return True
            else:
                logger.error(f"Failed to send intent question to {phone_number}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error asking intent question: {e}", exc_info=True)
            return False
    
    async def analyze_intent(self, user_message: str) -> dict:
        """
        Analyze user message to determine intent and requirement clarity
        
        Args:
            user_message: User's message text
            
        Returns:
            Dictionary with intent analysis including:
            - intent: Detected intent (serious_inquiry, information_seeking, etc.)
            - requirement_clarity: Clarity score (0-25)
            - summary: Summary of the requirement
        """
        try:
            prompt = f"""Analyze the following user message and determine:
1. Intent: Is this a serious inquiry or just information seeking?
2. Requirement clarity: How clearly has the user defined their requirement? (Score 0-25)
3. Summary: Brief summary of what they're looking for

User message: "{user_message}"

Respond in JSON format:
{{
    "intent": "serious_inquiry" or "information_seeking" or "unclear",
    "requirement_clarity": <score 0-25>,
    "summary": "<brief summary>",
    "confidence": <0-1>
}}"""

            response = self.openai_client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": "You are an expert at analyzing customer inquiries and determining their intent and requirement clarity."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=200
            )
            
            import json
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            logger.info(f"Intent analysis result: {result}")
            return result
            
        except Exception as e:
            logger.error(f"Error analyzing intent: {e}", exc_info=True)
            # Fallback response
            return {
                "intent": "unclear",
                "requirement_clarity": 0,
                "summary": user_message[:100],
                "confidence": 0.0
            }
    
    def update_context(self, context: ConversationContext, intent_response: str, clarity_score: int) -> ConversationContext:
        """
        Update conversation context with intent qualification results
        
        Args:
            context: Current conversation context
            intent_response: User's intent response
            clarity_score: Requirement clarity score (0-25)
            
        Returns:
            Updated context
        """
        context.intent_response = intent_response
        context.requirement_clarity_score = clarity_score
        context.state = ConversationFlowState.BUDGET_QUALIFICATION
        return context
