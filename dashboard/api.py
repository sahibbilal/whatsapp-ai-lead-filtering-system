"""
Dashboard API endpoints
"""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime, timedelta
from database.connection import get_db
from dashboard.analytics import AnalyticsEngine
from dashboard.reports import ReportGenerator
from database.lead_repository import LeadRepository
from database.conversation_repository import ConversationRepository
from routing.agent_manager import AgentManager
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
async def get_statistics(
    start_date: Optional[str] = Query(None, description="Start date (ISO format)"),
    end_date: Optional[str] = Query(None, description="End date (ISO format)"),
    db: Session = Depends(get_db)
):
    """Get overall statistics"""
    analytics = AnalyticsEngine(db)
    
    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None
    
    lead_stats = analytics.get_lead_statistics(start, end)
    conv_stats = analytics.get_conversation_analytics(start, end)
    conversion_metrics = analytics.get_conversion_metrics(start, end)
    
    return {
        "leads": lead_stats,
        "conversations": conv_stats,
        "conversions": conversion_metrics
    }


@router.get("/leads")
async def get_leads_dashboard(
    status: Optional[str] = Query(None, description="Filter by status"),
    min_score: Optional[int] = Query(None, description="Minimum score"),
    max_score: Optional[int] = Query(None, description="Maximum score"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db)
):
    """Get leads for dashboard"""
    lead_repo = LeadRepository(db)
    
    from database.models import LeadStatus
    status_filter = LeadStatus(status) if status else None
    
    leads = lead_repo.get_all(
        skip=skip,
        limit=limit,
        status=status_filter,
        min_score=min_score,
        max_score=max_score
    )
    
    return {
        "leads": [
            {
                "id": lead.id,
                "phone_number": lead.phone_number,
                "name": lead.name,
                "email": lead.email,
                "total_score": lead.total_score,
                "status": lead.status.value if lead.status else None,
                "created_at": lead.created_at.isoformat() if lead.created_at else None,
                "assigned_agent_id": lead.assigned_agent_id
            }
            for lead in leads
        ],
        "total": lead_repo.count_by_status(),
        "pagination": {
            "skip": skip,
            "limit": limit
        }
    }


@router.get("/conversions")
async def get_conversion_metrics(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get conversion metrics"""
    analytics = AnalyticsEngine(db)
    
    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None
    
    return analytics.get_conversion_metrics(start, end)


@router.get("/agents")
async def get_agent_performance(
    agent_id: Optional[int] = Query(None, description="Specific agent ID"),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get agent performance metrics"""
    analytics = AnalyticsEngine(db)
    
    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None
    
    return analytics.get_agent_performance(agent_id, start, end)


@router.get("/conversations")
async def get_conversation_analytics(
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db)
):
    """Get conversation analytics"""
    analytics = AnalyticsEngine(db)
    
    start = datetime.fromisoformat(start_date) if start_date else None
    end = datetime.fromisoformat(end_date) if end_date else None
    
    return analytics.get_conversation_analytics(start, end)


@router.get("/trends")
async def get_trends(
    days: int = Query(30, ge=1, le=365, description="Number of days"),
    db: Session = Depends(get_db)
):
    """Get trends over specified days"""
    analytics = AnalyticsEngine(db)
    return analytics.get_trends(days)


@router.get("/reports/daily")
async def get_daily_report(
    date: Optional[str] = Query(None, description="Date (ISO format, defaults to today)"),
    db: Session = Depends(get_db)
):
    """Generate daily report"""
    report_gen = ReportGenerator()
    
    report_date = datetime.fromisoformat(date) if date else datetime.utcnow()
    return report_gen.generate_daily_report(report_date)


@router.get("/reports/weekly")
async def get_weekly_report(
    week_start: Optional[str] = Query(None, description="Week start date (ISO format)"),
    db: Session = Depends(get_db)
):
    """Generate weekly report"""
    report_gen = ReportGenerator()
    
    start = datetime.fromisoformat(week_start) if week_start else None
    return report_gen.generate_weekly_report(start)


@router.get("/reports/monthly")
async def get_monthly_report(
    month: Optional[int] = Query(None, ge=1, le=12),
    year: Optional[int] = Query(None, ge=2020),
    db: Session = Depends(get_db)
):
    """Generate monthly report"""
    report_gen = ReportGenerator()
    return report_gen.generate_monthly_report(month, year)


@router.get("/reports/custom")
async def get_custom_report(
    start_date: str = Query(..., description="Start date (ISO format)"),
    end_date: str = Query(..., description="End date (ISO format)"),
    include_agents: bool = Query(True),
    db: Session = Depends(get_db)
):
    """Generate custom date range report"""
    report_gen = ReportGenerator()
    
    start = datetime.fromisoformat(start_date)
    end = datetime.fromisoformat(end_date)
    
    return report_gen.generate_custom_report(start, end, include_agents)
