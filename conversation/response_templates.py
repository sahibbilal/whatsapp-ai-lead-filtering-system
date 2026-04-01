"""
Response templates for conversation flow
"""
from typing import List, Dict


class ResponseTemplates:
    """Templates for WhatsApp message responses"""
    
    @staticmethod
    def welcome_message() -> str:
        """Welcome message template"""
        return (
            "👋 Welcome! I'm here to help you find the perfect solution.\n\n"
            "I'll ask you a few quick questions to understand your needs better. "
            "This will help us provide you with the most relevant information.\n\n"
            "Let's get started! 😊"
        )
    
    @staticmethod
    def intent_question() -> str:
        """Intent qualification question"""
        return (
            "What are you looking for today?\n\n"
            "Please describe your requirement or what you'd like to know more about."
        )
    
    @staticmethod
    def budget_question() -> str:
        """Budget qualification question"""
        return (
            "💰 What's your budget range for this project?\n\n"
            "Please select an option that best fits your budget:"
        )
    
    @staticmethod
    def budget_options() -> List[Dict[str, str]]:
        """Budget selection button options"""
        return [
            {"id": "budget_1", "title": "Under $1,000"},
            {"id": "budget_2", "title": "$1,000 - $5,000"},
            {"id": "budget_3", "title": "$5,000 - $10,000"},
            {"id": "budget_4", "title": "$10,000 - $25,000"},
            {"id": "budget_5", "title": "$25,000+"},
            {"id": "budget_6", "title": "Not sure yet"}
        ]
    
    @staticmethod
    def timeline_question() -> str:
        """Timeline qualification question"""
        return (
            "⏰ When are you looking to get started?\n\n"
            "Please select your preferred timeline:"
        )
    
    @staticmethod
    def timeline_options() -> List[Dict[str, str]]:
        """Timeline selection button options"""
        return [
            {"id": "timeline_1", "title": "Immediately (within 1 week)"},
            {"id": "timeline_2", "title": "Soon (1-4 weeks)"},
            {"id": "timeline_3", "title": "This month"},
            {"id": "timeline_4", "title": "Next month"},
            {"id": "timeline_5", "title": "In 2-3 months"},
            {"id": "timeline_6", "title": "Just exploring"}
        ]
    
    @staticmethod
    def authority_question() -> str:
        """Decision authority question"""
        return (
            "✅ Are you the decision maker for this project?\n\n"
            "This helps us understand if you can make the final decision."
        )
    
    @staticmethod
    def authority_options() -> List[Dict[str, str]]:
        """Authority selection button options"""
        return [
            {"id": "authority_yes", "title": "Yes, I make decisions"},
            {"id": "authority_no", "title": "No, I need approval"},
            {"id": "authority_partial", "title": "Partially"}
        ]
    
    @staticmethod
    def thank_you_message() -> str:
        """Thank you message after qualification"""
        return (
            "🙏 Thank you for providing this information!\n\n"
            "We've received your details and will get back to you shortly with the best solution for your needs."
        )
    
    @staticmethod
    def hot_lead_message() -> str:
        """Message for hot leads being transferred to agent"""
        return (
            "🎯 Great! Based on your requirements, I'm connecting you with one of our specialists who can help you right away.\n\n"
            "They'll be with you shortly! 👥"
        )
    
    @staticmethod
    def warm_lead_message() -> str:
        """Message for warm leads"""
        return (
            "📋 Thank you for your interest! We've noted your requirements.\n\n"
            "Our team will follow up with you soon with more information tailored to your needs."
        )
    
    @staticmethod
    def cold_lead_message() -> str:
        """Message for cold leads"""
        return (
            "📚 Thanks for reaching out! We're here to help whenever you're ready.\n\n"
            "Feel free to ask any questions, and we'll be happy to assist you."
        )
    
    @staticmethod
    def invalid_response_message() -> str:
        """Message for invalid responses"""
        return (
            "I didn't quite understand that. Could you please try again?\n\n"
            "You can use the buttons above or type your response."
        )
    
    @staticmethod
    def error_message() -> str:
        """Generic error message"""
        return (
            "Oops! Something went wrong. Please try again in a moment.\n\n"
            "If the issue persists, please contact our support team."
        )
