"""
Follow-up trigger conditions
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from database.models import Lead, LeadStatus
from sqlalchemy.orm import Session
import logging

logger = logging.getLogger(__name__)


class FollowUpTrigger:
    """Manages follow-up trigger conditions"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def check_triggers(self, lead: Lead) -> List[Dict[str, Any]]:
        """
        Check if lead meets any follow-up trigger conditions
        
        Args:
            lead: Lead object to check
            
        Returns:
            List of trigger dictionaries with action information
        """
        triggers = []
        
        # Trigger 1: Warm lead - time since last contact
        if lead.status == LeadStatus.WARM:
            trigger = self._check_time_since_contact(lead, hours=24)
            if trigger:
                triggers.append(trigger)
        
        # Trigger 2: Cold lead - time since last contact
        if lead.status == LeadStatus.COLD:
            trigger = self._check_time_since_contact(lead, hours=48)
            if trigger:
                triggers.append(trigger)
        
        # Trigger 3: Status change trigger
        trigger = self._check_status_change(lead)
        if trigger:
            triggers.append(trigger)
        
        return triggers
    
    def _check_time_since_contact(self, lead: Lead, hours: int) -> Optional[Dict[str, Any]]:
        """
        Check if enough time has passed since last contact
        
        Args:
            lead: Lead object
            hours: Hours to wait before follow-up
            
        Returns:
            Trigger dictionary or None
        """
        if not lead.last_contacted_at:
            # Use created_at if last_contacted_at is not set
            last_contact = lead.created_at
        else:
            last_contact = lead.last_contacted_at
        
        if isinstance(last_contact, str):
            from dateutil import parser
            last_contact = parser.parse(last_contact)
        
        time_since_contact = datetime.utcnow() - last_contact.replace(tzinfo=None)
        
        if time_since_contact >= timedelta(hours=hours):
            return {
                "type": "time_based",
                "trigger": "time_since_contact",
                "hours_since_contact": time_since_contact.total_seconds() / 3600,
                "required_hours": hours,
                "lead_id": lead.id,
                "status": lead.status.value
            }
        
        return None
    
    def _check_status_change(self, lead: Lead) -> Optional[Dict[str, Any]]:
        """
        Check if lead status has changed (for immediate follow-up)
        
        Args:
            lead: Lead object
            
        Returns:
            Trigger dictionary or None
        """
        # Check if lead was recently updated (within last hour)
        if lead.updated_at:
            time_since_update = datetime.utcnow() - lead.updated_at.replace(tzinfo=None)
            
            if time_since_update <= timedelta(hours=1):
                return {
                    "type": "status_change",
                    "trigger": "recent_status_update",
                    "status": lead.status.value,
                    "lead_id": lead.id,
                    "hours_since_update": time_since_update.total_seconds() / 3600
                }
        
        return None
    
    def get_leads_for_followup(
        self,
        status: Optional[LeadStatus] = None,
        hours_since_contact: int = 24,
        limit: int = 100
    ) -> List[Lead]:
        """
        Get leads that are ready for follow-up
        
        Args:
            status: Filter by lead status (None for all)
            hours_since_contact: Minimum hours since last contact
            limit: Maximum number of leads to return
            
        Returns:
            List of Lead objects ready for follow-up
        """
        cutoff_time = datetime.utcnow() - timedelta(hours=hours_since_contact)
        
        query = self.db.query(Lead).filter(
            Lead.last_contacted_at <= cutoff_time
        )
        
        if status:
            query = query.filter(Lead.status == status)
        
        # Exclude hot leads (they're handled by agents)
        query = query.filter(Lead.status != LeadStatus.HOT)
        
        return query.order_by(Lead.last_contacted_at.asc()).limit(limit).all()
    
    def should_send_followup(self, lead: Lead, followup_count: int) -> bool:
        """
        Determine if follow-up should be sent based on lead and follow-up count
        
        Args:
            lead: Lead object
            followup_count: Number of follow-ups already sent
            
        Returns:
            True if follow-up should be sent, False otherwise
        """
        # Don't send follow-ups to hot leads (handled by agents)
        if lead.status == LeadStatus.HOT:
            return False
        
        # Limit number of follow-ups
        max_followups = 3 if lead.status == LeadStatus.WARM else 2
        
        if followup_count >= max_followups:
            return False
        
        # Check if lead has opted out (would need opt_out field in Lead model)
        # For now, assume all leads can receive follow-ups
        
        return True
