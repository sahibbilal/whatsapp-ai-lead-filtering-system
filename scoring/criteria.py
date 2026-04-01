"""
Lead scoring criteria definitions
"""
from enum import Enum
from typing import Dict, Any
import config


class ScoringCriteria:
    """Defines scoring criteria and weights"""
    
    # Maximum scores for each criterion
    MAX_REQUIREMENT_CLARITY = 25
    MAX_BUDGET = 25
    MAX_TIMELINE = 25
    MAX_AUTHORITY = 25
    
    # Total maximum score
    MAX_TOTAL = 100
    
    # Scoring thresholds
    HOT_THRESHOLD = config.settings.SCORE_HOT_THRESHOLD  # Default: 75
    WARM_THRESHOLD = config.settings.SCORE_WARM_THRESHOLD  # Default: 50
    
    @staticmethod
    def get_weights() -> Dict[str, int]:
        """Get scoring weights from configuration"""
        return {
            "requirement_clarity": config.settings.SCORE_REQUIREMENT_CLARITY_WEIGHT,
            "budget": config.settings.SCORE_BUDGET_WEIGHT,
            "timeline": config.settings.SCORE_TIMELINE_WEIGHT,
            "authority": config.settings.SCORE_AUTHORITY_WEIGHT,
        }
    
    @staticmethod
    def validate_score(score: int, max_score: int) -> int:
        """
        Validate and clamp score to valid range
        
        Args:
            score: Score to validate
            max_score: Maximum allowed score
            
        Returns:
            Validated score (0 to max_score)
        """
        return max(0, min(score, max_score))


class LeadCategory(str, Enum):
    """Lead category based on score"""
    HOT = "hot"
    WARM = "warm"
    COLD = "cold"


def categorize_lead(total_score: int) -> LeadCategory:
    """
    Categorize lead based on total score
    
    Args:
        total_score: Total lead score (0-100)
        
    Returns:
        LeadCategory (HOT, WARM, or COLD)
    """
    if total_score >= ScoringCriteria.HOT_THRESHOLD:
        return LeadCategory.HOT
    elif total_score >= ScoringCriteria.WARM_THRESHOLD:
        return LeadCategory.WARM
    else:
        return LeadCategory.COLD
