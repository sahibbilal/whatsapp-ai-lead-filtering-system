"""
Agent notification system - notifies agents of new lead assignments
"""
from typing import Optional, Dict, Any
from database.models import Agent, Lead
import logging
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import config

logger = logging.getLogger(__name__)


class AgentNotificationService:
    """Service for notifying agents of new assignments"""
    
    def __init__(self):
        self.smtp_enabled = False
        self.smtp_server = None
        self.smtp_port = None
        self.smtp_user = None
        self.smtp_password = None
        self._configure_smtp()
    
    def _configure_smtp(self):
        """Configure SMTP settings (if available)"""
        # In production, these would come from config
        # For now, notifications are optional
        pass
    
    async def notify_agent_assignment(self, agent: Agent, lead: Lead) -> bool:
        """
        Notify agent of new lead assignment
        
        Args:
            agent: Agent object
            lead: Lead object
            
        Returns:
            True if notification sent, False otherwise
        """
        try:
            # Send email notification if configured
            if self.smtp_enabled and agent.email:
                return await self._send_email_notification(agent, lead)
            
            # Log notification (in production, could use SMS, push notifications, etc.)
            logger.info(
                f"Agent {agent.name} ({agent.email}) assigned to lead {lead.id} "
                f"(Phone: {lead.phone_number}, Score: {lead.total_score})"
            )
            
            return True
            
        except Exception as e:
            logger.error(f"Error notifying agent: {e}", exc_info=True)
            return False
    
    async def _send_email_notification(self, agent: Agent, lead: Lead) -> bool:
        """
        Send email notification to agent
        
        Args:
            agent: Agent object
            lead: Lead object
            
        Returns:
            True if email sent, False otherwise
        """
        try:
            if not self.smtp_enabled:
                return False
            
            # Create email message
            msg = MIMEMultipart()
            msg['From'] = self.smtp_user
            msg['To'] = agent.email
            msg['Subject'] = f"New Hot Lead Assigned - Lead #{lead.id}"
            
            body = f"""
Hello {agent.name},

A new hot lead has been assigned to you:

Lead ID: {lead.id}
Phone Number: {lead.phone_number}
Name: {lead.name or 'Not provided'}
Email: {lead.email or 'Not provided'}
Score: {lead.total_score}/100

Qualification Details:
- Requirement Clarity: {lead.requirement_clarity_score}/25
- Budget: {lead.budget_selected or 'Not selected'}
- Timeline: {lead.timeline_selected or 'Not selected'}
- Decision Authority: {'Yes' if lead.decision_authority else 'No'}

Please contact this lead as soon as possible.

Best regards,
WhatsApp AI Lead Filtering System
"""
            
            msg.attach(MIMEText(body, 'plain'))
            
            # Send email
            server = smtplib.SMTP(self.smtp_server, self.smtp_port)
            server.starttls()
            server.login(self.smtp_user, self.smtp_password)
            server.send_message(msg)
            server.quit()
            
            logger.info(f"Email notification sent to {agent.email}")
            return True
            
        except Exception as e:
            logger.error(f"Error sending email notification: {e}", exc_info=True)
            return False
    
    def notify_queue_update(self, queue_size: int) -> bool:
        """
        Notify agents of queue size update
        
        Args:
            queue_size: Current queue size
            
        Returns:
            True if notification sent, False otherwise
        """
        try:
            logger.info(f"Queue update: {queue_size} leads waiting for assignment")
            # In production, could send notifications to all available agents
            return True
            
        except Exception as e:
            logger.error(f"Error sending queue update: {e}", exc_info=True)
            return False
