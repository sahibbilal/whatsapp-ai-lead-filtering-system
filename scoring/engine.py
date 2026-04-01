"""
Lead scoring engine - calculates lead scores based on qualification responses
"""
from typing import Dict, Any, Optional
from database.models import Lead, LeadStatus
from scoring.criteria import ScoringCriteria, categorize_lead, LeadCategory
from scoring.weights import ScoringWeights
import logging

logger = logging.getLogger(__name__)


class LeadScoringEngine:
    """Engine for calculating and managing lead scores"""
    
    def __init__(self):
        self.criteria = ScoringCriteria()
        self.weights = ScoringWeights()
    
    def calculate_score(
        self,
        requirement_clarity_score: int,
        budget_score: int,
        timeline_score: int,
        authority_score: int
    ) -> Dict[str, Any]:
        """
        Calculate total lead score from individual criterion scores
        
        Args:
            requirement_clarity_score: Requirement clarity score (0-25)
            budget_score: Budget score (0-25)
            timeline_score: Timeline score (0-25)
            authority_score: Authority score (0-25)
            
        Returns:
            Dictionary with score breakdown and total
        """
        # Validate scores
        req_score = self.criteria.validate_score(requirement_clarity_score, self.criteria.MAX_REQUIREMENT_CLARITY)
        budget = self.criteria.validate_score(budget_score, self.criteria.MAX_BUDGET)
        timeline = self.criteria.validate_score(timeline_score, self.criteria.MAX_TIMELINE)
        authority = self.criteria.validate_score(authority_score, self.criteria.MAX_AUTHORITY)
        
        # Calculate total score
        total_score = req_score + budget + timeline + authority
        
        # Categorize lead
        category = categorize_lead(total_score)
        
        return {
            "requirement_clarity_score": req_score,
            "budget_score": budget,
            "timeline_score": timeline,
            "authority_score": authority,
            "total_score": total_score,
            "category": category.value,
            "max_score": self.criteria.MAX_TOTAL,
            "hot_threshold": self.criteria.HOT_THRESHOLD,
            "warm_threshold": self.criteria.WARM_THRESHOLD
        }
    
    def score_lead(self, lead: Lead) -> Dict[str, Any]:
        """
        Score an existing lead from database
        
        Args:
            lead: Lead database object
            
        Returns:
            Dictionary with score breakdown
        """
        return self.calculate_score(
            requirement_clarity_score=lead.requirement_clarity_score,
            budget_score=lead.budget_score,
            timeline_score=lead.timeline_score,
            authority_score=lead.authority_score
        )
    
    def update_lead_score(self, lead: Lead) -> Lead:
        """
        Update lead's total score and status based on current scores
        
        Args:
            lead: Lead database object
            
        Returns:
            Updated lead object
        """
        score_result = self.score_lead(lead)
        
        lead.total_score = score_result["total_score"]
        
        # Update status based on category
        category = score_result["category"]
        if category == "hot":
            lead.status = LeadStatus.HOT
        elif category == "warm":
            lead.status = LeadStatus.WARM
        else:
            lead.status = LeadStatus.COLD
        
        logger.info(
            f"Updated lead {lead.id} score: {lead.total_score}, "
            f"status: {lead.status.value}, category: {category}"
        )
        
        return lead
    
    def get_score_breakdown(self, lead: Lead) -> Dict[str, Any]:
        """
        Get detailed score breakdown for a lead
        
        Args:
            lead: Lead database object
            
        Returns:
            Detailed score breakdown dictionary
        """
        score_result = self.score_lead(lead)
        
        return {
            "lead_id": lead.id,
            "phone_number": lead.phone_number,
            "scores": {
                "requirement_clarity": {
                    "score": lead.requirement_clarity_score,
                    "max": self.criteria.MAX_REQUIREMENT_CLARITY,
                    "percentage": (lead.requirement_clarity_score / self.criteria.MAX_REQUIREMENT_CLARITY) * 100
                },
                "budget": {
                    "score": lead.budget_score,
                    "max": self.criteria.MAX_BUDGET,
                    "percentage": (lead.budget_score / self.criteria.MAX_BUDGET) * 100,
                    "selected": lead.budget_selected
                },
                "timeline": {
                    "score": lead.timeline_score,
                    "max": self.criteria.MAX_TIMELINE,
                    "percentage": (lead.timeline_score / self.criteria.MAX_TIMELINE) * 100,
                    "selected": lead.timeline_selected
                },
                "authority": {
                    "score": lead.authority_score,
                    "max": self.criteria.MAX_AUTHORITY,
                    "percentage": (lead.authority_score / self.criteria.MAX_AUTHORITY) * 100,
                    "has_authority": lead.decision_authority
                }
            },
            "total": {
                "score": score_result["total_score"],
                "max": score_result["max_score"],
                "percentage": (score_result["total_score"] / score_result["max_score"]) * 100,
                "category": score_result["category"]
            },
            "status": lead.status.value,
            "thresholds": {
                "hot": score_result["hot_threshold"],
                "warm": score_result["warm_threshold"]
            }
        }
