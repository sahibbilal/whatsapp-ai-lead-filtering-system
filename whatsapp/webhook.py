"""
Webhook handler for receiving WhatsApp messages
"""
from fastapi import APIRouter, Request, Response, Query, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import logging
from whatsapp.api_client import WhatsAppAPIClient

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/webhook", tags=["webhook"])

# Initialize WhatsApp API client
whatsapp_client = WhatsAppAPIClient()


class WebhookEntry(BaseModel):
    """Webhook entry model"""
    id: str
    changes: List[Dict[str, Any]]


class WebhookValue(BaseModel):
    """Webhook value model"""
    messaging_product: str
    metadata: Dict[str, Any]
    contacts: Optional[List[Dict[str, Any]]] = None
    messages: Optional[List[Dict[str, Any]]] = None
    statuses: Optional[List[Dict[str, Any]]] = None


class WebhookChange(BaseModel):
    """Webhook change model"""
    value: WebhookValue
    field: str


class WebhookPayload(BaseModel):
    """Webhook payload model"""
    object: str
    entry: List[WebhookEntry]


@router.get("")
async def verify_webhook(
    mode: str = Query(..., description="Verification mode"),
    token: str = Query(..., description="Verification token"),
    challenge: str = Query(..., description="Challenge string")
):
    """
    Verify webhook during WhatsApp Business API setup
    This endpoint is called by WhatsApp to verify the webhook URL
    """
    logger.info(f"Webhook verification request: mode={mode}, token={token}")
    
    challenge_response = whatsapp_client.verify_webhook(mode, token, challenge)
    
    if challenge_response:
        logger.info("Webhook verification successful")
        return Response(content=challenge_response, media_type="text/plain")
    else:
        logger.warning("Webhook verification failed")
        raise HTTPException(status_code=403, detail="Verification failed")


@router.post("")
async def receive_webhook(request: Request):
    """
    Receive webhook notifications from WhatsApp Business API
    Handles incoming messages, message statuses, and other events
    """
    try:
        payload = await request.json()
        logger.info(f"Received webhook payload: {payload}")
        
        # Parse webhook payload
        webhook_data = WebhookPayload(**payload)
        
        # Process each entry
        for entry in webhook_data.entry:
            for change in entry.changes:
                if change.get("field") == "messages":
                    value = change.get("value", {})
                    
                    # Handle incoming messages
                    if "messages" in value:
                        messages = value["messages"]
                        contacts = value.get("contacts", [])
                        metadata = value.get("metadata", {})
                        
                        for message in messages:
                            await process_incoming_message(
                                message=message,
                                contacts=contacts,
                                metadata=metadata
                            )
                    
                    # Handle message statuses
                    if "statuses" in value:
                        statuses = value["statuses"]
                        for status in statuses:
                            await process_message_status(status)
        
        # Return 200 OK to acknowledge receipt
        return {"status": "success"}
    
    except Exception as e:
        logger.error(f"Error processing webhook: {e}", exc_info=True)
        # Still return 200 to prevent WhatsApp from retrying
        return {"status": "error", "message": str(e)}


async def process_incoming_message(
    message: Dict[str, Any],
    contacts: List[Dict[str, Any]],
    metadata: Dict[str, Any]
):
    """
    Process incoming WhatsApp message
    
    Args:
        message: Message data from webhook
        contacts: Contact information
        metadata: Message metadata
    """
    try:
        message_id = message.get("id")
        from_number = message.get("from")
        message_type = message.get("type")
        timestamp = message.get("timestamp")
        
        # Extract message content based on type
        content = ""
        button_id = None
        
        if message_type == "text":
            content = message.get("text", {}).get("body", "")
        elif message_type == "interactive":
            interactive = message.get("interactive", {})
            if "button_reply" in interactive:
                button_id = interactive["button_reply"].get("id", "")
                content = interactive["button_reply"].get("title", "")
            elif "list_reply" in interactive:
                button_id = interactive["list_reply"].get("id", "")
                content = interactive["list_reply"].get("title", "")
        
        # Get contact name if available
        contact_name = None
        if contacts:
            contact_name = contacts[0].get("profile", {}).get("name")
        
        logger.info(
            f"Received message from {from_number}: "
            f"type={message_type}, content={content[:50]}, button_id={button_id}"
        )
        
        # Mark message as read
        try:
            whatsapp_client.mark_message_as_read(message_id)
        except Exception as e:
            logger.warning(f"Failed to mark message as read: {e}")
        
        # Process message through conversation flow
        from conversation.flow_manager import ConversationFlowManager
        flow_manager = ConversationFlowManager()
        
        result = await flow_manager.handle_message(
            phone_number=from_number,
            message_text=content,
            message_id=message_id,
            message_type=message_type,
            button_id=button_id
        )
        
        logger.info(f"Conversation flow result: {result}")
        
    except Exception as e:
        logger.error(f"Error processing incoming message: {e}", exc_info=True)


async def process_message_status(status: Dict[str, Any]):
    """
    Process message status updates (sent, delivered, read, etc.)
    
    Args:
        status: Status data from webhook
    """
    try:
        message_id = status.get("id")
        status_type = status.get("status")
        recipient_id = status.get("recipient_id")
        timestamp = status.get("timestamp")
        
        logger.info(
            f"Message status update: message_id={message_id}, "
            f"status={status_type}, recipient={recipient_id}"
        )
        
        # TODO: Update message status in database
        # This will be implemented in Milestone 4
        
    except Exception as e:
        logger.error(f"Error processing message status: {e}", exc_info=True)
