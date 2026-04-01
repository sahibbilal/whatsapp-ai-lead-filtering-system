"""
Scoring weight configuration
"""
from typing import Dict
import config


class ScoringWeights:
    """Manages scoring weights configuration"""
    
    @staticmethod
    def get_default_weights() -> Dict[str, int]:
        """Get default scoring weights"""
        return {
            "requirement_clarity": 25,
            "budget": 25,
            "timeline": 25,
            "authority": 25
        }
    
    @staticmethod
    def get_current_weights() -> Dict[str, int]:
        """Get current scoring weights from configuration"""
        return {
            "requirement_clarity": config.settings.SCORE_REQUIREMENT_CLARITY_WEIGHT,
            "budget": config.settings.SCORE_BUDGET_WEIGHT,
            "timeline": config.settings.SCORE_TIMELINE_WEIGHT,
            "authority": config.settings.SCORE_AUTHORITY_WEIGHT
        }
    
    @staticmethod
    def validate_weights(weights: Dict[str, int]) -> bool:
        """
        Validate that weights sum to 100
        
        Args:
            weights: Dictionary of weights
            
        Returns:
            True if weights are valid, False otherwise
        """
        total = sum(weights.values())
        return total == 100
    
    @staticmethod
    def normalize_weights(weights: Dict[str, int]) -> Dict[str, float]:
        """
        Normalize weights to percentages (0-1)
        
        Args:
            weights: Dictionary of weights
            
        Returns:
            Dictionary of normalized weights
        """
        total = sum(weights.values())
        if total == 0:
            return {k: 0.0 for k in weights}
        return {k: v / total for k, v in weights.items()}
