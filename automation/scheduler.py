"""
Follow-up scheduling system
"""
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.models import Lead, LeadStatus
from database.connection import get_db
from automation.triggers import FollowUpTrigger
from automation.messages import FollowUpMessages
from whatsapp.api_client import WhatsAppAPIClient
import logging
import asyncio

logger = logging.getLogger(__name__)


class FollowUpScheduler:
    """Schedules and sends follow-up messages"""
    
    def __init__(self):
        self.whatsapp_client = WhatsAppAPIClient()
        self.messages = FollowUpMessages()
        self.db = next(get_db())
        self.trigger = FollowUpTrigger(self.db)
    
    async def process_followups(self) -> Dict[str, Any]:
        """
        Process all pending follow-ups
        
        Returns:
            Dictionary with processing results
        """
        try:
            results = {
                "warm_leads_processed": 0,
                "cold_leads_processed": 0,
                "errors": 0
            }
            
            # Get warm leads for follow-up
            warm_leads = self.trigger.get_leads_for_followup(
                status=LeadStatus.WARM,
                hours_since_contact=24,
                limit=50
            )
            
            for lead in warm_leads:
                if await self._send_followup(lead, LeadStatus.WARM):
                    results["warm_leads_processed"] += 1
                else:
                    results["errors"] += 1
            
            # Get cold leads for follow-up
            cold_leads = self.trigger.get_leads_for_followup(
                status=LeadStatus.COLD,
                hours_since_contact=48,
                limit=50
            )
            
            for lead in cold_leads:
                if await self._send_followup(lead, LeadStatus.COLD):
                    results["cold_leads_processed"] += 1
                else:
                    results["errors"] += 1
            
            logger.info(f"Follow-up processing complete: {results}")
            return results
            
        except Exception as e:
            logger.error(f"Error processing follow-ups: {e}", exc_info=True)
            return {"error": str(e)}
    
    async def _send_followup(self, lead: Lead, status: LeadStatus) -> bool:
        """
        Send follow-up message to a lead
        
        Args:
            lead: Lead object
            status: Lead status
            
        Returns:
            True if sent successfully, False otherwise
        """
        try:
            # Get appropriate message
            if status == LeadStatus.WARM:
                messages = self.messages.get_warm_lead_messages()
                message = messages[0]["message"]  # First follow-up
            else:
                messages = self.messages.get_cold_lead_messages()
                message = messages[0]["message"]  # First follow-up
            
            # Send message
            response = self.whatsapp_client.send_text_message(
                to=lead.phone_number,
                message=message
            )
            
            if response.get("messages"):
                # Update last_contacted_at
                lead.last_contacted_at = datetime.utcnow()
                self.db.commit()
                
                logger.info(f"Follow-up sent to lead {lead.id} ({lead.phone_number})")
                return True
            else:
                logger.error(f"Failed to send follow-up to lead {lead.id}: {response}")
                return False
                
        except Exception as e:
            logger.error(f"Error sending follow-up: {e}", exc_info=True)
            return False
    
    def schedule_followup(
        self,
        lead_id: int,
        delay_hours: int,
        message: Optional[str] = None
    ) -> bool:
        """
        Schedule a follow-up for a specific lead
        
        Args:
            lead_id: Lead ID
            delay_hours: Hours to wait before sending
            message: Custom message (optional)
            
        Returns:
            True if scheduled, False otherwise
        """
        try:
            lead = self.db.query(Lead).filter(Lead.id == lead_id).first()
            if not lead:
                return False
            
            # Calculate scheduled time
            scheduled_time = datetime.utcnow() + timedelta(hours=delay_hours)
            
            # In production, this would use a task queue (Celery, RQ, etc.)
            # For now, we'll store it and process in the scheduler
            logger.info(
                f"Scheduled follow-up for lead {lead_id} at {scheduled_time}"
            )
            
            # TODO: Implement actual scheduling with task queue
            return True
            
        except Exception as e:
            logger.error(f"Error scheduling follow-up: {e}", exc_info=True)
            return False
    
    async def run_scheduled_tasks(self):
        """Run scheduled follow-up tasks (to be called periodically)"""
        logger.info("Running scheduled follow-up tasks")
        return await self.process_followups()
