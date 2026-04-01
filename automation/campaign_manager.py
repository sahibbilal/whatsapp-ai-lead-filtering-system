"""
Campaign management for follow-up automation
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Lead, LeadStatus
from database.connection import get_db
from automation.messages import FollowUpMessages
from automation.scheduler import FollowUpScheduler
from automation.triggers import FollowUpTrigger
import logging

logger = logging.getLogger(__name__)


class CampaignManager:
    """Manages follow-up campaigns"""
    
    def __init__(self):
        self.db = next(get_db())
        self.scheduler = FollowUpScheduler()
        self.messages = FollowUpMessages()
        self.trigger = FollowUpTrigger(self.db)
    
    def create_campaign(
        self,
        name: str,
        target_status: LeadStatus,
        messages: List[Dict[str, Any]],
        enabled: bool = True
    ) -> Dict[str, Any]:
        """
        Create a new follow-up campaign
        
        Args:
            name: Campaign name
            target_status: Target lead status (WARM or COLD)
            messages: List of message configurations with delays
            enabled: Whether campaign is enabled
            
        Returns:
            Campaign configuration dictionary
        """
        campaign = {
            "name": name,
            "target_status": target_status.value,
            "messages": messages,
            "enabled": enabled,
            "created_at": datetime.utcnow().isoformat()
        }
        
        logger.info(f"Created campaign: {name} for {target_status.value} leads")
        return campaign
    
    def get_campaign_for_status(self, status: LeadStatus) -> Optional[Dict[str, Any]]:
        """
        Get campaign configuration for a lead status
        
        Args:
            status: Lead status
            
        Returns:
            Campaign configuration or None
        """
        if status == LeadStatus.WARM:
            return {
                "name": "Warm Lead Follow-up",
                "target_status": "warm",
                "messages": self.messages.get_warm_lead_messages(),
                "enabled": True
            }
        elif status == LeadStatus.COLD:
            return {
                "name": "Cold Lead Follow-up",
                "target_status": "cold",
                "messages": self.messages.get_cold_lead_messages(),
                "enabled": True
            }
        
        return None
    
    async def execute_campaign(self, campaign: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a follow-up campaign
        
        Args:
            campaign: Campaign configuration
            
        Returns:
            Execution results
        """
        if not campaign.get("enabled"):
            return {"status": "skipped", "reason": "Campaign disabled"}
        
        try:
            target_status = LeadStatus(campaign["target_status"])
            leads = self.trigger.get_leads_for_followup(
                status=target_status,
                hours_since_contact=24,
                limit=100
            )
            
            results = {
                "campaign_name": campaign["name"],
                "leads_found": len(leads),
                "messages_sent": 0,
                "errors": 0
            }
            
            for lead in leads:
                success = await self.scheduler._send_followup(lead, target_status)
                if success:
                    results["messages_sent"] += 1
                else:
                    results["errors"] += 1
            
            logger.info(f"Campaign '{campaign['name']}' executed: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error executing campaign: {e}", exc_info=True)
            return {"status": "error", "message": str(e)}
    
    def track_followup(
        self,
        lead_id: int,
        message_type: str,
        sent_at: datetime
    ) -> bool:
        """
        Track a sent follow-up message
        
        Args:
            lead_id: Lead ID
            message_type: Type of follow-up message
            sent_at: When the message was sent
            
        Returns:
            True if tracked, False otherwise
        """
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if lead:
                lead.last_contacted_at = sent_at
                self.db.commit()
                logger.info(f"Tracked follow-up for lead {lead_id}: {message_type}")
                return True
            return False
            
        except Exception as e:
            logger.error(f"Error tracking follow-up: {e}", exc_info=True)
            return False
    
    def get_campaign_statistics(self, campaign_name: str) -> Dict[str, Any]:
        """
        Get statistics for a campaign
        
        Args:
            campaign_name: Campaign name
            
        Returns:
            Statistics dictionary
        """
        # In production, this would query a campaign tracking table
        return {
            "campaign_name": campaign_name,
            "total_sent": 0,
            "total_delivered": 0,
            "total_read": 0,
            "total_replied": 0
        }
