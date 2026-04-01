"""
Agent management - handles agent operations
"""
from typing import List, Optional, Dict, Any
from sqlalchemy.orm import Session
from database.models import Agent, Lead, LeadStatus
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class AgentManager:
    """Manages agent operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create_agent(self, agent_data: Dict[str, Any]) -> Agent:
        """
        Create a new agent
        
        Args:
            agent_data: Dictionary with agent data (name, email, phone, etc.)
            
        Returns:
            Created Agent object
        """
        agent = Agent(**agent_data)
        self.db.add(agent)
        self.db.commit()
        self.db.refresh(agent)
        logger.info(f"Created agent: {agent.id} - {agent.name}")
        return agent
    
    def get_agent(self, agent_id: int) -> Optional[Agent]:
        """Get agent by ID"""
        return self.db.query(Agent).filter(Agent.id == agent_id).first()
    
    def get_all_agents(self, active_only: bool = True) -> List[Agent]:
        """
        Get all agents
        
        Args:
            active_only: If True, only return active agents
            
        Returns:
            List of Agent objects
        """
        query = self.db.query(Agent)
        if active_only:
            query = query.filter(Agent.is_active == True)
        return query.all()
    
    def get_available_agents(self) -> List[Agent]:
        """Get list of available agents"""
        return self.db.query(Agent).filter(
            Agent.is_active == True,
            Agent.is_available == True,
            Agent.current_conversations < Agent.max_conversations
        ).all()
    
    def update_agent(self, agent_id: int, update_data: Dict[str, Any]) -> Optional[Agent]:
        """
        Update agent data
        
        Args:
            agent_id: Agent ID
            update_data: Dictionary with fields to update
            
        Returns:
            Updated Agent object or None if not found
        """
        agent = self.get_agent(agent_id)
        if not agent:
            return None
        
        for key, value in update_data.items():
            if hasattr(agent, key):
                setattr(agent, key, value)
        
        self.db.commit()
        self.db.refresh(agent)
        logger.info(f"Updated agent: {agent_id}")
        return agent
    
    def set_agent_availability(self, agent_id: int, is_available: bool) -> bool:
        """
        Set agent availability status
        
        Args:
            agent_id: Agent ID
            is_available: Availability status
            
        Returns:
            True if updated, False otherwise
        """
        agent = self.get_agent(agent_id)
        if not agent:
            return False
        
        agent.is_available = is_available
        agent.last_active_at = datetime.utcnow()
        self.db.commit()
        
        logger.info(f"Agent {agent_id} availability set to {is_available}")
        return True
    
    def get_agent_leads(self, agent_id: int, status: Optional[LeadStatus] = None) -> List[Lead]:
        """
        Get leads assigned to an agent
        
        Args:
            agent_id: Agent ID
            status: Optional filter by lead status
            
        Returns:
            List of Lead objects
        """
        query = self.db.query(Lead).filter(Lead.assigned_agent_id == agent_id)
        
        if status:
            query = query.filter(Lead.status == status)
        
        return query.order_by(Lead.created_at.desc()).all()
    
    def get_agent_statistics(self, agent_id: int) -> Dict[str, Any]:
        """
        Get statistics for an agent
        
        Args:
            agent_id: Agent ID
            
        Returns:
            Dictionary with agent statistics
        """
        agent = self.get_agent(agent_id)
        if not agent:
            return {}
        
        total_leads = self.db.query(Lead).filter(Lead.assigned_agent_id == agent_id).count()
        hot_leads = self.db.query(Lead).filter(
            Lead.assigned_agent_id == agent_id,
            Lead.status == LeadStatus.HOT
        ).count()
        
        return {
            "agent_id": agent.id,
            "name": agent.name,
            "email": agent.email,
            "is_active": agent.is_active,
            "is_available": agent.is_available,
            "current_conversations": agent.current_conversations,
            "max_conversations": agent.max_conversations,
            "total_leads_assigned": total_leads,
            "hot_leads_assigned": hot_leads,
            "capacity_utilization": (agent.current_conversations / agent.max_conversations * 100) if agent.max_conversations > 0 else 0
        }
    
    def release_lead(self, lead_id: int) -> bool:
        """
        Release a lead from an agent (unassign)
        
        Args:
            lead_id: Lead ID to release
            
        Returns:
            True if released, False otherwise
        """
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if not lead or not lead.assigned_agent_id:
                return False
            
            agent_id = lead.assigned_agent_id
            agent = self.get_agent(agent_id)
            
            if agent:
                agent.current_conversations = max(0, agent.current_conversations - 1)
                if agent.current_conversations < agent.max_conversations:
                    agent.is_available = True
            
            lead.assigned_agent_id = None
            lead.assigned_at = None
            
            self.db.commit()
            logger.info(f"Released lead {lead_id} from agent {agent_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error releasing lead: {e}", exc_info=True)
            self.db.rollback()
            return False
