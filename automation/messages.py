"""
Follow-up message templates for warm and cold leads
"""
from typing import Dict, List
from database.models import LeadStatus


class FollowUpMessages:
    """Templates for follow-up messages"""
    
    @staticmethod
    def get_warm_lead_messages() -> List[Dict[str, str]]:
        """Get follow-up messages for warm leads"""
        return [
            {
                "delay_hours": 24,
                "message": (
                    "👋 Hi! We noticed you were interested in our services earlier.\n\n"
                    "We'd love to help you find the perfect solution. "
                    "Is there anything specific you'd like to know more about?"
                )
            },
            {
                "delay_hours": 72,
                "message": (
                    "💡 Just checking in! We're here whenever you're ready to move forward.\n\n"
                    "Feel free to reply with any questions - we're happy to help! 😊"
                )
            },
            {
                "delay_hours": 168,  # 1 week
                "message": (
                    "🌟 We're still here for you! If your timeline has changed or you have new questions, "
                    "we'd be happy to assist.\n\n"
                    "Reply anytime to continue the conversation!"
                )
            }
        ]
    
    @staticmethod
    def get_cold_lead_messages() -> List[Dict[str, str]]:
        """Get follow-up messages for cold leads"""
        return [
            {
                "delay_hours": 48,
                "message": (
                    "📚 Thanks for your interest! We have helpful resources and information available.\n\n"
                    "If you'd like to learn more, just reply and we'll be happy to help! 😊"
                )
            },
            {
                "delay_hours": 336,  # 2 weeks
                "message": (
                    "💼 We're here whenever you're ready to explore your options.\n\n"
                    "Feel free to reach out if you have any questions!"
                )
            }
        ]
    
    @staticmethod
    def get_custom_message(lead_status: LeadStatus, message_type: str = "default") -> str:
        """
        Get custom follow-up message based on lead status
        
        Args:
            lead_status: Lead status (WARM or COLD)
            message_type: Type of message (default, reminder, offer, etc.)
            
        Returns:
            Message text
        """
        if lead_status == LeadStatus.WARM:
            if message_type == "reminder":
                return (
                    "⏰ Friendly reminder: We're here to help whenever you're ready!\n\n"
                    "If you have any questions or need more information, just let us know. 😊"
                )
            elif message_type == "offer":
                return (
                    "🎁 Special offer: We have some great solutions that might interest you!\n\n"
                    "Reply to learn more about how we can help. 😊"
                )
            else:
                return FollowUpMessages.get_warm_lead_messages()[0]["message"]
        
        else:  # COLD
            if message_type == "educational":
                return (
                    "📖 Did you know? We have helpful guides and resources available.\n\n"
                    "Reply if you'd like to receive more information! 📚"
                )
            else:
                return FollowUpMessages.get_cold_lead_messages()[0]["message"]
    
    @staticmethod
    def get_unsubscribe_message() -> str:
        """Message for unsubscribe confirmation"""
        return (
            "✅ You've been unsubscribed from follow-up messages.\n\n"
            "You can still reach out to us anytime if you need assistance. "
            "Thank you for your interest!"
        )
