"""
Lead routing logic based on scores
"""
from typing import Optional, List, Dict, Any
from database.models import Lead, LeadStatus, Agent
from scoring.criteria import LeadCategory, categorize_lead
from scoring.engine import LeadScoringEngine
from routing.handoff import HumanTakeoverHandler
from routing.notification import AgentNotificationService
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)


class LeadRouter:
    """Routes leads based on their scores"""
    
    def __init__(self):
        self.scoring_engine = LeadScoringEngine()
        self.handoff_handler = HumanTakeoverHandler()
        self.notification_service = AgentNotificationService()
    
    async def route_lead(self, lead: Lead, db: Session) -> Dict[str, Any]:
        """
        Route a lead based on its score
        
        Args:
            lead: Lead database object
            db: Database session
            
        Returns:
            Dictionary with routing information
        """
        # Update lead score if needed
        lead = self.scoring_engine.update_lead_score(lead)
        db.commit()
        
        category = categorize_lead(lead.total_score)
        
        routing_result = {
            "lead_id": lead.id,
            "phone_number": lead.phone_number,
            "score": lead.total_score,
            "category": category.value,
            "status": lead.status.value,
            "action": None,
            "agent_id": None
        }
        
        if category == LeadCategory.HOT:
            # Route to human agent
            routing_result["action"] = "assign_to_agent"
            agent = self._assign_to_agent(lead, db)
            if agent:
                routing_result["agent_id"] = agent.id
                logger.info(f"Hot lead {lead.id} assigned to agent {agent.id}")
                
                # Initiate handoff
                handoff_result = await self.handoff_handler.initiate_handoff(lead.id)
                if handoff_result.get("status") == "success":
                    # Notify agent
                    await self.notification_service.notify_agent_assignment(agent, lead)
            else:
                logger.warning(f"No available agent for hot lead {lead.id}")
                routing_result["action"] = "queue_for_agent"
        
        elif category == LeadCategory.WARM:
            # Schedule follow-up
            routing_result["action"] = "schedule_followup"
            logger.info(f"Warm lead {lead.id} scheduled for follow-up")
        
        else:  # COLD
            # Standard auto-response
            routing_result["action"] = "auto_response"
            logger.info(f"Cold lead {lead.id} sent auto-response")
        
        return routing_result
    
    def _assign_to_agent(self, lead: Lead, db: Session) -> Optional[Agent]:
        """
        Assign lead to an available agent
        
        Args:
            lead: Lead to assign
            db: Database session
            
        Returns:
            Assigned Agent object or None if no agent available
        """
        # Find available agent with capacity
        agent = db.query(Agent).filter(
            Agent.is_active == True,
            Agent.is_available == True,
            Agent.current_conversations < Agent.max_conversations
        ).first()
        
        if agent:
            lead.assigned_agent_id = agent.id
            agent.current_conversations += 1
            if agent.current_conversations >= agent.max_conversations:
                agent.is_available = False
            db.commit()
            return agent
        
        return None
    
    def get_leads_by_category(
        self,
        category: LeadCategory,
        db: Session,
        limit: Optional[int] = None
    ) -> List[Lead]:
        """
        Get leads by category
        
        Args:
            category: Lead category (HOT, WARM, COLD)
            db: Database session
            limit: Maximum number of leads to return
            
        Returns:
            List of Lead objects
        """
        status_map = {
            LeadCategory.HOT: LeadStatus.HOT,
            LeadCategory.WARM: LeadStatus.WARM,
            LeadCategory.COLD: LeadStatus.COLD
        }
        
        query = db.query(Lead).filter(Lead.status == status_map[category])
        
        if limit:
            query = query.limit(limit)
        
        return query.all()
    
    def get_hot_leads_queue(self, db: Session, limit: int = 10) -> List[Lead]:
        """
        Get queue of hot leads waiting for agent assignment
        
        Args:
            db: Database session
            limit: Maximum number of leads to return
            
        Returns:
            List of unassigned hot leads
        """
        return db.query(Lead).filter(
            Lead.status == LeadStatus.HOT,
            Lead.assigned_agent_id == None
        ).order_by(Lead.total_score.desc(), Lead.created_at.asc()).limit(limit).all()
