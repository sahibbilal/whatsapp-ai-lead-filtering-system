"""
Call records and follow-up API endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime
from database.connection import get_db
from database.models import CallRecord, Lead
from database.lead_repository import LeadRepository
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/calls", tags=["calls"])


@router.get("")
async def get_call_records(
    lead_id: Optional[int] = Query(None, description="Filter by lead ID"),
    agent_id: Optional[int] = Query(None, description="Filter by agent ID"),
    followup_required: Optional[bool] = Query(None, description="Filter by follow-up required"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get call records with optional filters"""
    query = db.query(CallRecord)
    
    if lead_id:
        query = query.filter(CallRecord.lead_id == lead_id)
    if agent_id:
        query = query.filter(CallRecord.agent_id == agent_id)
    if followup_required is not None:
        query = query.filter(CallRecord.followup_required == followup_required)
    
    call_records = query.order_by(CallRecord.created_at.desc()).offset(skip).limit(limit).all()
    
    lead_repo = LeadRepository(db)
    records = []
    for call in call_records:
        lead = lead_repo.get_by_id(call.lead_id)
        records.append({
            "id": call.id,
            "lead_id": call.lead_id,
            "lead_phone": lead.phone_number if lead else None,
            "lead_name": lead.name if lead else None,
            "agent_id": call.agent_id,
            "call_type": call.call_type,
            "duration_seconds": call.duration_seconds,
            "outcome": call.outcome,
            "notes": call.notes,
            "followup_required": call.followup_required,
            "followup_date": call.followup_date.isoformat() if call.followup_date else None,
            "followup_completed": call.followup_completed,
            "created_at": call.created_at.isoformat() if call.created_at else None
        })
    
    return {
        "call_records": records,
        "total": len(records),
        "pagination": {"skip": skip, "limit": limit}
    }


@router.get("/followups")
async def get_followups(
    pending_only: bool = Query(True, description="Get only pending follow-ups"),
    db: Session = Depends(get_db)
):
    """Get call records that require follow-up"""
    query = db.query(CallRecord).filter(CallRecord.followup_required == True)
    
    if pending_only:
        query = query.filter(CallRecord.followup_completed == False)
    
    followups = query.order_by(CallRecord.followup_date.asc()).all()
    
    lead_repo = LeadRepository(db)
    records = []
    for call in followups:
        lead = lead_repo.get_by_id(call.lead_id)
        records.append({
            "id": call.id,
            "lead_id": call.lead_id,
            "lead_phone": lead.phone_number if lead else None,
            "lead_name": lead.name if lead else None,
            "followup_date": call.followup_date.isoformat() if call.followup_date else None,
            "notes": call.notes,
            "created_at": call.created_at.isoformat() if call.created_at else None
        })
    
    return {
        "followups": records,
        "total": len(records)
    }
