"""
Analytics calculations for dashboard
"""
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, extract
from database.models import Lead, LeadStatus, Conversation, Agent
from database.lead_repository import LeadRepository
from database.conversation_repository import ConversationRepository
import logging

logger = logging.getLogger(__name__)


class AnalyticsEngine:
    """Engine for calculating analytics and metrics"""
    
    def __init__(self, db: Session):
        self.db = db
        self.lead_repo = LeadRepository(db)
        self.conv_repo = ConversationRepository(db)
    
    def get_lead_statistics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get lead statistics
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            Dictionary with lead statistics
        """
        query = self.db.query(Lead)
        
        if start_date:
            query = query.filter(Lead.created_at >= start_date)
        if end_date:
            query = query.filter(Lead.created_at <= end_date)
        
        total = query.count()
        
        # Status breakdown
        status_counts = {}
        for status in LeadStatus:
            count_query = query.filter(Lead.status == status)
            status_counts[status.value] = count_query.count()
        
        # Score statistics
        avg_score = self.db.query(func.avg(Lead.total_score)).scalar() or 0
        max_score = self.db.query(func.max(Lead.total_score)).scalar() or 0
        min_score = self.db.query(func.min(Lead.total_score)).scalar() or 0
        
        # Score distribution
        score_ranges = {
            "hot": query.filter(Lead.total_score >= 75).count(),
            "warm": query.filter(Lead.total_score >= 50, Lead.total_score < 75).count(),
            "cold": query.filter(Lead.total_score < 50).count()
        }
        
        return {
            "total_leads": total,
            "status_breakdown": status_counts,
            "score_statistics": {
                "average": round(avg_score, 2),
                "maximum": max_score,
                "minimum": min_score
            },
            "score_distribution": score_ranges,
            "period": {
                "start": start_date.isoformat() if start_date else None,
                "end": end_date.isoformat() if end_date else None
            }
        }
    
    def get_conversion_metrics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get conversion metrics
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            Dictionary with conversion metrics
        """
        query = self.db.query(Lead)
        
        if start_date:
            query = query.filter(Lead.created_at >= start_date)
        if end_date:
            query = query.filter(Lead.created_at <= end_date)
        
        total = query.count()
        hot = query.filter(Lead.status == LeadStatus.HOT).count()
        warm = query.filter(Lead.status == LeadStatus.WARM).count()
        cold = query.filter(Lead.status == LeadStatus.COLD).count()
        qualified = query.filter(Lead.status == LeadStatus.QUALIFIED).count()
        converted = query.filter(Lead.status == LeadStatus.CONVERTED).count()
        
        return {
            "total_leads": total,
            "hot_leads": hot,
            "warm_leads": warm,
            "cold_leads": cold,
            "qualified_leads": qualified,
            "converted_leads": converted,
            "conversion_rates": {
                "hot_to_qualified": round((qualified / hot * 100) if hot > 0 else 0, 2),
                "qualified_to_converted": round((converted / qualified * 100) if qualified > 0 else 0, 2),
                "overall": round((converted / total * 100) if total > 0 else 0, 2)
            }
        }
    
    def get_agent_performance(
        self,
        agent_id: Optional[int] = None,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get agent performance metrics
        
        Args:
            agent_id: Specific agent ID (None for all agents)
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            Dictionary with agent performance metrics
        """
        query = self.db.query(Lead).filter(Lead.assigned_agent_id.isnot(None))
        
        if agent_id:
            query = query.filter(Lead.assigned_agent_id == agent_id)
        if start_date:
            query = query.filter(Lead.assigned_at >= start_date)
        if end_date:
            query = query.filter(Lead.assigned_at <= end_date)
        
        if agent_id:
            agent = self.db.query(Agent).filter(Agent.id == agent_id).first()
            if not agent:
                return {}
            
            total_assigned = query.count()
            hot_assigned = query.filter(Lead.status == LeadStatus.HOT).count()
            qualified = query.filter(Lead.status == LeadStatus.QUALIFIED).count()
            converted = query.filter(Lead.status == LeadStatus.CONVERTED).count()
            
            return {
                "agent_id": agent.id,
                "agent_name": agent.name,
                "total_assigned": total_assigned,
                "hot_leads_assigned": hot_assigned,
                "qualified_leads": qualified,
                "converted_leads": converted,
                "qualification_rate": round((qualified / total_assigned * 100) if total_assigned > 0 else 0, 2),
                "conversion_rate": round((converted / total_assigned * 100) if total_assigned > 0 else 0, 2)
            }
        else:
            # Aggregate for all agents
            agents = self.db.query(Agent).filter(Agent.is_active == True).all()
            agent_stats = []
            
            for agent in agents:
                agent_query = query.filter(Lead.assigned_agent_id == agent.id)
                total = agent_query.count()
                
                if total > 0:
                    agent_stats.append({
                        "agent_id": agent.id,
                        "agent_name": agent.name,
                        "total_assigned": total,
                        "qualified": agent_query.filter(Lead.status == LeadStatus.QUALIFIED).count(),
                        "converted": agent_query.filter(Lead.status == LeadStatus.CONVERTED).count()
                    })
            
            return {
                "total_agents": len(agents),
                "agent_performance": agent_stats
            }
    
    def get_conversation_analytics(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> Dict[str, Any]:
        """
        Get conversation analytics
        
        Args:
            start_date: Start date for filtering
            end_date: End date for filtering
            
        Returns:
            Dictionary with conversation analytics
        """
        query = self.db.query(Conversation)
        
        if start_date:
            query = query.filter(Conversation.timestamp >= start_date)
        if end_date:
            query = query.filter(Conversation.timestamp <= end_date)
        
        total = query.count()
        inbound = query.filter(Conversation.direction == "inbound").count()
        outbound = query.filter(Conversation.direction == "outbound").count()
        
        # Average messages per lead
        unique_leads = query.distinct(Conversation.phone_number).count()
        avg_messages = round(total / unique_leads, 2) if unique_leads > 0 else 0
        
        # Messages by day
        daily_messages = self.db.query(
            func.date(Conversation.timestamp).label('date'),
            func.count(Conversation.id).label('count')
        ).group_by(func.date(Conversation.timestamp)).all()
        
        return {
            "total_conversations": total,
            "inbound_messages": inbound,
            "outbound_messages": outbound,
            "unique_leads": unique_leads,
            "average_messages_per_lead": avg_messages,
            "daily_breakdown": [
                {"date": str(date), "count": count}
                for date, count in daily_messages
            ]
        }
    
    def get_trends(
        self,
        days: int = 30
    ) -> Dict[str, Any]:
        """
        Get trends over specified days
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with trend data
        """
        start_date = datetime.utcnow() - timedelta(days=days)
        
        # Daily lead creation trend
        daily_leads = self.db.query(
            func.date(Lead.created_at).label('date'),
            func.count(Lead.id).label('count')
        ).filter(
            Lead.created_at >= start_date
        ).group_by(func.date(Lead.created_at)).all()
        
        # Daily score trend
        daily_scores = self.db.query(
            func.date(Lead.created_at).label('date'),
            func.avg(Lead.total_score).label('avg_score')
        ).filter(
            Lead.created_at >= start_date
        ).group_by(func.date(Lead.created_at)).all()
        
        return {
            "period_days": days,
            "daily_leads": [
                {"date": str(date), "count": count}
                for date, count in daily_leads
            ],
            "daily_average_scores": [
                {"date": str(date), "average_score": round(avg_score, 2)}
                for date, avg_score in daily_scores
            ]
        }
