"""
Agent assignment queue system for hot leads
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import asc
from database.models import Lead, Agent, LeadStatus, AgentAssignment
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AgentQueue:
    """Manages queue of leads waiting for agent assignment"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def add_to_queue(self, lead_id: int) -> bool:
        """
        Add a lead to the agent queue
        
        Args:
            lead_id: Lead ID to add to queue
            
        Returns:
            True if added successfully, False otherwise
        """
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if not lead:
                logger.warning(f"Lead {lead_id} not found")
                return False
            
            if lead.status != LeadStatus.HOT:
                logger.warning(f"Lead {lead_id} is not HOT, cannot add to queue")
                return False
            
            # Check if already assigned
            if lead.assigned_agent_id:
                logger.info(f"Lead {lead_id} already assigned to agent {lead.assigned_agent_id}")
                return True
            
            logger.info(f"Added lead {lead_id} to agent queue")
            return True
            
        except Exception as e:
            logger.error(f"Error adding lead to queue: {e}", exc_info=True)
            return False
    
    def get_queue(self, limit: int = 20) -> List[Lead]:
        """
        Get queue of unassigned hot leads
        
        Args:
            limit: Maximum number of leads to return
            
        Returns:
            List of Lead objects ordered by priority
        """
        return self.db.query(Lead).filter(
            Lead.status == LeadStatus.HOT,
            Lead.assigned_agent_id == None
        ).order_by(
            Lead.total_score.desc(),  # Highest score first
            Lead.created_at.asc()      # Oldest first for same score
        ).limit(limit).all()
    
    def get_queue_size(self) -> int:
        """Get number of leads in queue"""
        return self.db.query(Lead).filter(
            Lead.status == LeadStatus.HOT,
            Lead.assigned_agent_id == None
        ).count()
    
    def assign_next_lead(self, agent_id: int) -> Optional[Lead]:
        """
        Assign next lead from queue to an agent
        
        Args:
            agent_id: Agent ID to assign lead to
            
        Returns:
            Assigned Lead object or None if no leads in queue
        """
        try:
            agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
            if not agent:
                logger.warning(f"Agent {agent_id} not found")
                return None
            
            if not agent.is_active or not agent.is_available:
                logger.warning(f"Agent {agent_id} is not available")
                return None
            
            if agent.current_conversations >= agent.max_conversations:
                logger.warning(f"Agent {agent_id} has reached max conversations")
                return None
            
            # Get next lead from queue
            lead = self.get_queue(limit=1)
            if not lead:
                logger.info("No leads in queue")
                return None
            
            lead = lead[0]
            
            # Assign lead to agent
            lead.assigned_agent_id = agent_id
            lead.assigned_at = datetime.utcnow()
            agent.current_conversations += 1
            
            # Update agent availability
            if agent.current_conversations >= agent.max_conversations:
                agent.is_available = False
            
            # Create assignment record
            assignment = AgentAssignment(
                lead_id=lead.id,
                agent_id=agent_id,
                status="accepted"
            )
            self.db.add(assignment)
            self.db.commit()
            
            logger.info(f"Assigned lead {lead.id} to agent {agent_id}")
            return lead
            
        except Exception as e:
            logger.error(f"Error assigning lead: {e}", exc_info=True)
            self.db.rollback()
            return None
    
    def remove_from_queue(self, lead_id: int) -> bool:
        """
        Remove a lead from the queue (e.g., if assigned or status changed)
        
        Args:
            lead_id: Lead ID to remove
            
        Returns:
            True if removed, False otherwise
        """
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if not lead:
                return False
            
            # Lead is removed from queue when assigned or status changes
            # This is handled automatically by the assignment logic
            logger.info(f"Lead {lead_id} removed from queue")
            return True
            
        except Exception as e:
            logger.error(f"Error removing lead from queue: {e}", exc_info=True)
            return False
