"""
Report generation for dashboard
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database.connection import get_db
from dashboard.analytics import AnalyticsEngine
from database.lead_repository import LeadRepository
import logging

logger = logging.getLogger(__name__)


class ReportGenerator:
    """Generates reports for dashboard"""
    
    def __init__(self):
        self.db = next(get_db())
        self.analytics = AnalyticsEngine(self.db)
        self.lead_repo = LeadRepository(self.db)
    
    def generate_daily_report(self, date: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Generate daily report
        
        Args:
            date: Date for report (defaults to today)
            
        Returns:
            Daily report dictionary
        """
        if not date:
            date = datetime.utcnow()
        
        start_date = date.replace(hour=0, minute=0, second=0, microsecond=0)
        end_date = start_date + timedelta(days=1)
        
        lead_stats = self.analytics.get_lead_statistics(start_date, end_date)
        conv_stats = self.analytics.get_conversation_analytics(start_date, end_date)
        conversion_metrics = self.analytics.get_conversion_metrics(start_date, end_date)
        
        return {
            "date": date.isoformat(),
            "leads": lead_stats,
            "conversations": conv_stats,
            "conversions": conversion_metrics,
            "summary": {
                "new_leads_today": lead_stats["total_leads"],
                "hot_leads": lead_stats["status_breakdown"].get("hot", 0),
                "messages_exchanged": conv_stats["total_conversations"],
                "average_score": lead_stats["score_statistics"]["average"]
            }
        }
    
    def generate_weekly_report(self, week_start: Optional[datetime] = None) -> Dict[str, Any]:
        """
        Generate weekly report
        
        Args:
            week_start: Start of week (defaults to start of current week)
            
        Returns:
            Weekly report dictionary
        """
        if not week_start:
            today = datetime.utcnow()
            week_start = today - timedelta(days=today.weekday())
        
        week_start = week_start.replace(hour=0, minute=0, second=0, microsecond=0)
        week_end = week_start + timedelta(days=7)
        
        lead_stats = self.analytics.get_lead_statistics(week_start, week_end)
        conv_stats = self.analytics.get_conversation_analytics(week_start, week_end)
        conversion_metrics = self.analytics.get_conversion_metrics(week_start, week_end)
        trends = self.analytics.get_trends(days=7)
        
        return {
            "period": {
                "start": week_start.isoformat(),
                "end": week_end.isoformat(),
                "type": "weekly"
            },
            "leads": lead_stats,
            "conversations": conv_stats,
            "conversions": conversion_metrics,
            "trends": trends,
            "summary": {
                "total_leads": lead_stats["total_leads"],
                "hot_leads": lead_stats["status_breakdown"].get("hot", 0),
                "conversion_rate": conversion_metrics["conversion_rates"]["overall"],
                "average_score": lead_stats["score_statistics"]["average"]
            }
        }
    
    def generate_monthly_report(self, month: Optional[int] = None, year: Optional[int] = None) -> Dict[str, Any]:
        """
        Generate monthly report
        
        Args:
            month: Month number (1-12, defaults to current month)
            year: Year (defaults to current year)
            
        Returns:
            Monthly report dictionary
        """
        if not month or not year:
            now = datetime.utcnow()
            month = month or now.month
            year = year or now.year
        
        start_date = datetime(year, month, 1)
        if month == 12:
            end_date = datetime(year + 1, 1, 1)
        else:
            end_date = datetime(year, month + 1, 1)
        
        lead_stats = self.analytics.get_lead_statistics(start_date, end_date)
        conv_stats = self.analytics.get_conversation_analytics(start_date, end_date)
        conversion_metrics = self.analytics.get_conversion_metrics(start_date, end_date)
        agent_performance = self.analytics.get_agent_performance(start_date=start_date, end_date=end_date)
        trends = self.analytics.get_trends(days=30)
        
        return {
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
                "type": "monthly",
                "month": month,
                "year": year
            },
            "leads": lead_stats,
            "conversations": conv_stats,
            "conversions": conversion_metrics,
            "agent_performance": agent_performance,
            "trends": trends,
            "summary": {
                "total_leads": lead_stats["total_leads"],
                "hot_leads": lead_stats["status_breakdown"].get("hot", 0),
                "conversion_rate": conversion_metrics["conversion_rates"]["overall"],
                "average_score": lead_stats["score_statistics"]["average"],
                "total_conversations": conv_stats["total_conversations"]
            }
        }
    
    def generate_custom_report(
        self,
        start_date: datetime,
        end_date: datetime,
        include_agents: bool = True
    ) -> Dict[str, Any]:
        """
        Generate custom date range report
        
        Args:
            start_date: Start date
            end_date: End date
            include_agents: Whether to include agent performance
            
        Returns:
            Custom report dictionary
        """
        lead_stats = self.analytics.get_lead_statistics(start_date, end_date)
        conv_stats = self.analytics.get_conversation_analytics(start_date, end_date)
        conversion_metrics = self.analytics.get_conversion_metrics(start_date, end_date)
        
        report = {
            "period": {
                "start": start_date.isoformat(),
                "end": end_date.isoformat(),
                "type": "custom"
            },
            "leads": lead_stats,
            "conversations": conv_stats,
            "conversions": conversion_metrics
        }
        
        if include_agents:
            report["agent_performance"] = self.analytics.get_agent_performance(
                start_date=start_date,
                end_date=end_date
            )
        
        return report
