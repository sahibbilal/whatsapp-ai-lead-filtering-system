"""
Tests for lead scoring engine
"""
import pytest
from scoring.engine import LeadScoringEngine
from scoring.criteria import categorize_lead, LeadCategory


class TestLeadScoringEngine:
    """Test cases for lead scoring"""
    
    def setup_method(self):
        """Set up test fixtures"""
        self.engine = LeadScoringEngine()
    
    def test_calculate_score_hot_lead(self):
        """Test scoring a hot lead"""
        result = self.engine.calculate_score(
            requirement_clarity_score=25,
            budget_score=25,
            timeline_score=25,
            authority_score=25
        )
        
        assert result["total_score"] == 100
        assert result["category"] == "hot"
        assert result["requirement_clarity_score"] == 25
        assert result["budget_score"] == 25
    
    def test_calculate_score_warm_lead(self):
        """Test scoring a warm lead"""
        result = self.engine.calculate_score(
            requirement_clarity_score=15,
            budget_score=15,
            timeline_score=15,
            authority_score=15
        )
        
        assert result["total_score"] == 60
        assert result["category"] == "warm"
    
    def test_calculate_score_cold_lead(self):
        """Test scoring a cold lead"""
        result = self.engine.calculate_score(
            requirement_clarity_score=5,
            budget_score=5,
            timeline_score=5,
            authority_score=5
        )
        
        assert result["total_score"] == 20
        assert result["category"] == "cold"
    
    def test_score_validation(self):
        """Test score validation and clamping"""
        # Test scores above maximum
        result = self.engine.calculate_score(
            requirement_clarity_score=100,  # Should be clamped to 25
            budget_score=50,  # Should be clamped to 25
            timeline_score=30,  # Should be clamped to 25
            authority_score=25
        )
        
        assert result["total_score"] == 100  # All maxed out
        assert result["category"] == "hot"
    
    def test_categorize_lead(self):
        """Test lead categorization"""
        assert categorize_lead(100) == LeadCategory.HOT
        assert categorize_lead(75) == LeadCategory.HOT
        assert categorize_lead(74) == LeadCategory.WARM
        assert categorize_lead(50) == LeadCategory.WARM
        assert categorize_lead(49) == LeadCategory.COLD
        assert categorize_lead(0) == LeadCategory.COLD
