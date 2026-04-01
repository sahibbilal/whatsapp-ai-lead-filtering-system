"""
Tests for conversation flow
"""
import pytest
from conversation.states import ConversationContext, ConversationFlowState
from conversation.budget import BudgetQualifier
from conversation.timeline import TimelineQualifier
from conversation.authority import AuthorityQualifier


class TestConversationFlow:
    """Test cases for conversation flow"""
    
    def test_conversation_context_creation(self):
        """Test creating conversation context"""
        context = ConversationContext("+1234567890")
        
        assert context.phone_number == "+1234567890"
        assert context.state == ConversationFlowState.INITIAL
        assert context.total_score == 0
    
    def test_budget_qualifier_scores(self):
        """Test budget qualifier scoring"""
        qualifier = BudgetQualifier()
        
        budget_text, score = qualifier.process_budget_response("budget_5")
        assert score == 25
        assert budget_text == "$25,000+"
        
        budget_text, score = qualifier.process_budget_response("budget_6")
        assert score == 0
        assert budget_text == "Not sure yet"
    
    def test_timeline_qualifier_scores(self):
        """Test timeline qualifier scoring"""
        qualifier = TimelineQualifier()
        
        timeline_text, score = qualifier.process_timeline_response("timeline_1")
        assert score == 25
        assert timeline_text == "Immediately (within 1 week)"
        
        timeline_text, score = qualifier.process_timeline_response("timeline_6")
        assert score == 0
        assert timeline_text == "Just exploring"
    
    def test_authority_qualifier_scores(self):
        """Test authority qualifier scoring"""
        qualifier = AuthorityQualifier()
        
        auth_text, score, has_authority = qualifier.process_authority_response("authority_yes")
        assert score == 25
        assert has_authority == True
        
        auth_text, score, has_authority = qualifier.process_authority_response("authority_no")
        assert score == 5
        assert has_authority == False
