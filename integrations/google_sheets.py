"""
Google Sheets API integration for data synchronization
"""
from google.oauth2.credentials import Credentials
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from typing import List, Dict, Any, Optional
import config
import logging
import os

logger = logging.getLogger(__name__)


class GoogleSheetsClient:
    """Client for Google Sheets API operations"""
    
    SCOPES = ['https://www.googleapis.com/auth/spreadsheets']
    
    def __init__(self):
        self.spreadsheet_id = config.settings.GOOGLE_SHEETS_SPREADSHEET_ID
        self.credentials_file = config.settings.GOOGLE_SHEETS_CREDENTIALS_FILE
        self.service = None
        self._initialize_service()
    
    def _initialize_service(self):
        """Initialize Google Sheets API service"""
        try:
            if not self.credentials_file or not os.path.exists(self.credentials_file):
                logger.warning("Google Sheets credentials file not found. Google Sheets sync disabled.")
                return
            
            creds = service_account.Credentials.from_service_account_file(
                self.credentials_file,
                scopes=self.SCOPES
            )
            
            self.service = build('sheets', 'v4', credentials=creds)
            logger.info("Google Sheets API service initialized")
            
        except Exception as e:
            logger.error(f"Error initializing Google Sheets service: {e}", exc_info=True)
            self.service = None
    
    def _ensure_service(self) -> bool:
        """Ensure service is initialized"""
        if not self.service:
            logger.warning("Google Sheets service not available")
            return False
        return True
    
    def create_lead_sheet(self, sheet_name: str = "Leads") -> bool:
        """
        Create a new sheet for leads data
        
        Args:
            sheet_name: Name of the sheet to create
            
        Returns:
            True if successful, False otherwise
        """
        if not self._ensure_service():
            return False
        
        try:
            # Check if sheet already exists
            spreadsheet = self.service.spreadsheets().get(
                spreadsheetId=self.spreadsheet_id
            ).execute()
            
            existing_sheets = [s['properties']['title'] for s in spreadsheet.get('sheets', [])]
            if sheet_name in existing_sheets:
                logger.info(f"Sheet '{sheet_name}' already exists")
                return True
            
            # Create new sheet
            request_body = {
                'requests': [{
                    'addSheet': {
                        'properties': {
                            'title': sheet_name
                        }
                    }
                }]
            }
            
            self.service.spreadsheets().batchUpdate(
                spreadsheetId=self.spreadsheet_id,
                body=request_body
            ).execute()
            
            # Add headers
            headers = [
                'ID', 'Phone Number', 'Name', 'Email',
                'Requirement Clarity Score', 'Budget Selected', 'Budget Score',
                'Timeline Selected', 'Timeline Score',
                'Decision Authority', 'Authority Score',
                'Total Score', 'Status',
                'Assigned Agent ID', 'Assigned At',
                'Created At', 'Updated At', 'Last Contacted At'
            ]
            
            self.append_row(sheet_name, headers)
            logger.info(f"Created sheet '{sheet_name}' with headers")
            return True
            
        except HttpError as e:
            logger.error(f"Error creating sheet: {e}", exc_info=True)
            return False
    
    def append_row(self, sheet_name: str, values: List[Any]) -> bool:
        """
        Append a row to a sheet
        
        Args:
            sheet_name: Name of the sheet
            values: List of values to append
            
        Returns:
            True if successful, False otherwise
        """
        if not self._ensure_service():
            return False
        
        try:
            range_name = f"{sheet_name}!A:A"
            value_input_option = 'USER_ENTERED'
            
            body = {
                'values': [values]
            }
            
            result = self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption=value_input_option,
                body=body
            ).execute()
            
            logger.debug(f"Appended row to {sheet_name}: {result.get('updates', {}).get('updatedCells', 0)} cells")
            return True
            
        except HttpError as e:
            logger.error(f"Error appending row: {e}", exc_info=True)
            return False
    
    def sync_lead(self, lead_data: Dict[str, Any]) -> bool:
        """
        Sync a single lead to Google Sheets
        
        Args:
            lead_data: Lead data dictionary
            
        Returns:
            True if successful, False otherwise
        """
        if not self._ensure_service():
            return False
        
        try:
            # Ensure sheet exists
            self.create_lead_sheet()
            
            # Convert lead data to row
            row = [
                lead_data.get('id', ''),
                lead_data.get('phone_number', ''),
                lead_data.get('name', ''),
                lead_data.get('email', ''),
                lead_data.get('requirement_clarity_score', 0),
                lead_data.get('budget_selected', ''),
                lead_data.get('budget_score', 0),
                lead_data.get('timeline_selected', ''),
                lead_data.get('timeline_score', 0),
                lead_data.get('decision_authority', False),
                lead_data.get('authority_score', 0),
                lead_data.get('total_score', 0),
                lead_data.get('status', ''),
                lead_data.get('assigned_agent_id', ''),
                lead_data.get('assigned_at', ''),
                lead_data.get('created_at', ''),
                lead_data.get('updated_at', ''),
                lead_data.get('last_contacted_at', '')
            ]
            
            return self.append_row('Leads', row)
            
        except Exception as e:
            logger.error(f"Error syncing lead: {e}", exc_info=True)
            return False
    
    def update_lead_row(self, sheet_name: str, lead_id: int, values: List[Any]) -> bool:
        """
        Update a specific row in the sheet
        
        Args:
            sheet_name: Name of the sheet
            lead_id: Lead ID to find the row
            values: New values for the row
            
        Returns:
            True if successful, False otherwise
        """
        if not self._ensure_service():
            return False
        
        try:
            # Find the row with matching ID
            range_name = f"{sheet_name}!A:A"
            result = self.service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range=range_name
            ).execute()
            
            rows = result.get('values', [])
            row_index = None
            
            for i, row in enumerate(rows[1:], start=2):  # Skip header row
                if row and str(row[0]) == str(lead_id):
                    row_index = i
                    break
            
            if not row_index:
                logger.warning(f"Lead ID {lead_id} not found in sheet")
                return False
            
            # Update the row
            range_name = f"{sheet_name}!A{row_index}:R{row_index}"
            body = {
                'values': [values]
            }
            
            self.service.spreadsheets().values().update(
                spreadsheetId=self.spreadsheet_id,
                range=range_name,
                valueInputOption='USER_ENTERED',
                body=body
            ).execute()
            
            logger.info(f"Updated row {row_index} for lead {lead_id}")
            return True
            
        except HttpError as e:
            logger.error(f"Error updating row: {e}", exc_info=True)
            return False
