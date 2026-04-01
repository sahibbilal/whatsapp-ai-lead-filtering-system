"""
Data synchronization service - syncs data between database and Google Sheets
"""
from typing import List, Optional
from database.connection import get_db
from database.models import Lead
from database.lead_repository import LeadRepository
from integrations.google_sheets import GoogleSheetsClient
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SyncService:
    """Service for synchronizing data to Google Sheets"""
    
    def __init__(self):
        self.sheets_client = GoogleSheetsClient()
        self.db = next(get_db())
        self.lead_repo = LeadRepository(self.db)
    
    def sync_lead(self, lead_id: int) -> bool:
        """
        Sync a single lead to Google Sheets
        
        Args:
            lead_id: Lead ID to sync
            
        Returns:
            True if successful, False otherwise
        """
        try:
            lead = self.lead_repo.get_by_id(lead_id)
            if not lead:
                logger.warning(f"Lead {lead_id} not found")
                return False
            
            lead_data = self._lead_to_dict(lead)
            return self.sheets_client.sync_lead(lead_data)
            
        except Exception as e:
            logger.error(f"Error syncing lead {lead_id}: {e}", exc_info=True)
            return False
    
    def sync_all_leads(self, limit: Optional[int] = None) -> int:
        """
        Sync all leads to Google Sheets
        
        Args:
            limit: Maximum number of leads to sync (None for all)
            
        Returns:
            Number of leads successfully synced
        """
        try:
            leads = self.lead_repo.get_all(limit=limit or 10000)
            synced_count = 0
            
            for lead in leads:
                if self.sync_lead(lead.id):
                    synced_count += 1
            
            logger.info(f"Synced {synced_count}/{len(leads)} leads to Google Sheets")
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing all leads: {e}", exc_info=True)
            return 0
    
    def sync_new_leads(self, hours: int = 24) -> int:
        """
        Sync leads created within specified hours
        
        Args:
            hours: Number of hours to look back
            
        Returns:
            Number of leads synced
        """
        try:
            from datetime import timedelta
            cutoff_time = datetime.utcnow() - timedelta(hours=hours)
            
            leads = self.db.query(Lead).filter(
                Lead.created_at >= cutoff_time
            ).all()
            
            synced_count = 0
            for lead in leads:
                if self.sync_lead(lead.id):
                    synced_count += 1
            
            logger.info(f"Synced {synced_count}/{len(leads)} new leads")
            return synced_count
            
        except Exception as e:
            logger.error(f"Error syncing new leads: {e}", exc_info=True)
            return 0
    
    def _lead_to_dict(self, lead: Lead) -> dict:
        """
        Convert Lead model to dictionary for Google Sheets
        
        Args:
            lead: Lead database object
            
        Returns:
            Dictionary with lead data
        """
        return {
            'id': lead.id,
            'phone_number': lead.phone_number,
            'name': lead.name or '',
            'email': lead.email or '',
            'requirement_clarity_score': lead.requirement_clarity_score,
            'budget_selected': lead.budget_selected or '',
            'budget_score': lead.budget_score,
            'timeline_selected': lead.timeline_selected or '',
            'timeline_score': lead.timeline_score,
            'decision_authority': lead.decision_authority,
            'authority_score': lead.authority_score,
            'total_score': lead.total_score,
            'status': lead.status.value if lead.status else '',
            'assigned_agent_id': lead.assigned_agent_id or '',
            'assigned_at': lead.assigned_at.isoformat() if lead.assigned_at else '',
            'created_at': lead.created_at.isoformat() if lead.created_at else '',
            'updated_at': lead.updated_at.isoformat() if lead.updated_at else '',
            'last_contacted_at': lead.last_contacted_at.isoformat() if lead.last_contacted_at else ''
        }
    
    def export_leads_to_csv_format(self, leads: List[Lead]) -> List[List[str]]:
        """
        Export leads to CSV format (for manual export)
        
        Args:
            leads: List of Lead objects
            
        Returns:
            List of rows (each row is a list of strings)
        """
        headers = [
            'ID', 'Phone Number', 'Name', 'Email',
            'Requirement Clarity Score', 'Budget Selected', 'Budget Score',
            'Timeline Selected', 'Timeline Score',
            'Decision Authority', 'Authority Score',
            'Total Score', 'Status',
            'Assigned Agent ID', 'Assigned At',
            'Created At', 'Updated At', 'Last Contacted At'
        ]
        
        rows = [headers]
        
        for lead in leads:
            row = [
                str(lead.id),
                lead.phone_number,
                lead.name or '',
                lead.email or '',
                str(lead.requirement_clarity_score),
                lead.budget_selected or '',
                str(lead.budget_score),
                lead.timeline_selected or '',
                str(lead.timeline_score),
                'Yes' if lead.decision_authority else 'No',
                str(lead.authority_score),
                str(lead.total_score),
                lead.status.value if lead.status else '',
                str(lead.assigned_agent_id) if lead.assigned_agent_id else '',
                lead.assigned_at.isoformat() if lead.assigned_at else '',
                lead.created_at.isoformat() if lead.created_at else '',
                lead.updated_at.isoformat() if lead.updated_at else '',
                lead.last_contacted_at.isoformat() if lead.last_contacted_at else ''
            ]
            rows.append(row)
        
        return rows
