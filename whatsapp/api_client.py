"""
WhatsApp Business API client for sending and receiving messages
"""
import requests
import logging
from typing import Optional, Dict, List, Any
import config

logger = logging.getLogger(__name__)


class WhatsAppAPIClient:
    """Client for interacting with WhatsApp Business API"""
    
    BASE_URL = "https://graph.facebook.com/v18.0"
    
    def __init__(self):
        self.access_token = config.settings.WHATSAPP_ACCESS_TOKEN
        self.phone_number_id = config.settings.WHATSAPP_PHONE_NUMBER_ID
        self.business_account_id = config.settings.WHATSAPP_BUSINESS_ACCOUNT_ID
        
    def _get_headers(self) -> Dict[str, str]:
        """Get request headers with authentication"""
        return {
            "Authorization": f"Bearer {self.access_token}",
            "Content-Type": "application/json"
        }
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Make HTTP request to WhatsApp API"""
        url = f"{self.BASE_URL}/{endpoint}"
        headers = self._get_headers()
        
        try:
            if method.upper() == "GET":
                response = requests.get(url, headers=headers, params=data)
            elif method.upper() == "POST":
                response = requests.post(url, headers=headers, json=data)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"WhatsApp API request failed: {e}")
            if hasattr(e.response, 'text'):
                logger.error(f"Response: {e.response.text}")
            raise
    
    def send_text_message(self, to: str, message: str) -> Dict[str, Any]:
        """
        Send a text message to a WhatsApp number
        
        Args:
            to: Recipient phone number (with country code, no +)
            message: Message text to send
            
        Returns:
            API response dictionary
        """
        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "text",
            "text": {
                "body": message
            }
        }
        
        endpoint = f"{self.phone_number_id}/messages"
        return self._make_request("POST", endpoint, data)
    
    def send_template_message(
        self, 
        to: str, 
        template_name: str, 
        language_code: str = "en",
        parameters: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """
        Send a template message to a WhatsApp number
        
        Args:
            to: Recipient phone number
            template_name: Name of the approved template
            language_code: Language code (default: en)
            parameters: Optional template parameters
            
        Returns:
            API response dictionary
        """
        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "template",
            "template": {
                "name": template_name,
                "language": {
                    "code": language_code
                }
            }
        }
        
        if parameters:
            data["template"]["components"] = [
                {
                    "type": "body",
                    "parameters": parameters
                }
            ]
        
        endpoint = f"{self.phone_number_id}/messages"
        return self._make_request("POST", endpoint, data)
    
    def send_interactive_message(
        self,
        to: str,
        header_text: Optional[str],
        body_text: str,
        footer_text: Optional[str],
        buttons: List[Dict[str, str]]
    ) -> Dict[str, Any]:
        """
        Send an interactive message with buttons
        
        Args:
            to: Recipient phone number
            header_text: Optional header text
            body_text: Main message body
            footer_text: Optional footer text
            buttons: List of button dictionaries with 'id' and 'title' keys
            
        Returns:
            API response dictionary
        """
        interactive_data = {
            "type": "button",
            "body": {
                "text": body_text
            },
            "action": {
                "buttons": [
                    {
                        "type": "reply",
                        "reply": {
                            "id": btn.get("id", f"btn_{i}"),
                            "title": btn.get("title", f"Option {i+1}")
                        }
                    }
                    for i, btn in enumerate(buttons[:3])  # WhatsApp allows max 3 buttons
                ]
            }
        }
        
        if header_text:
            interactive_data["header"] = {
                "type": "text",
                "text": header_text
            }
        
        if footer_text:
            interactive_data["footer"] = {
                "text": footer_text
            }
        
        data = {
            "messaging_product": "whatsapp",
            "to": to,
            "type": "interactive",
            "interactive": interactive_data
        }
        
        endpoint = f"{self.phone_number_id}/messages"
        return self._make_request("POST", endpoint, data)
    
    def mark_message_as_read(self, message_id: str) -> Dict[str, Any]:
        """
        Mark a message as read
        
        Args:
            message_id: WhatsApp message ID to mark as read
            
        Returns:
            API response dictionary
        """
        data = {
            "messaging_product": "whatsapp",
            "status": "read",
            "message_id": message_id
        }
        
        endpoint = f"{self.phone_number_id}/messages"
        return self._make_request("POST", endpoint, data)
    
    def get_phone_number_info(self) -> Dict[str, Any]:
        """
        Get information about the WhatsApp Business phone number
        
        Returns:
            Phone number information
        """
        endpoint = f"{self.phone_number_id}"
        return self._make_request("GET", endpoint)
    
    def verify_webhook(self, mode: str, token: str, challenge: str) -> Optional[str]:
        """
        Verify webhook during setup
        
        Args:
            mode: Verification mode from query params
            token: Verification token from query params
            challenge: Challenge string from query params
            
        Returns:
            Challenge string if verification succeeds, None otherwise
        """
        if mode == "subscribe" and token == config.settings.WHATSAPP_VERIFY_TOKEN:
            return challenge
        return None
