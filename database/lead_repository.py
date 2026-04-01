"""
Lead data repository - CRUD operations for leads
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import desc, asc
from database.models import Lead, LeadStatus
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class LeadRepository:
    """Repository for lead data operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def create(self, lead_data: Dict[str, Any]) -> Lead:
        """
        Create a new lead
        
        Args:
            lead_data: Dictionary with lead data
            
        Returns:
            Created Lead object
        """
        lead = Lead(**lead_data)
        self.db.add(lead)
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Created lead: {lead.id}")
        return lead
    
    def get_by_id(self, lead_id: int) -> Optional[Lead]:
        """Get lead by ID"""
        return self.db.query(Lead).filter(Lead.id == lead_id).first()
    
    def get_by_phone(self, phone_number: str) -> Optional[Lead]:
        """Get lead by phone number"""
        return self.db.query(Lead).filter(Lead.phone_number == phone_number).first()
    
    def update(self, lead_id: int, update_data: Dict[str, Any]) -> Optional[Lead]:
        """
        Update lead data
        
        Args:
            lead_id: Lead ID
            update_data: Dictionary with fields to update
            
        Returns:
            Updated Lead object or None if not found
        """
        lead = self.get_by_id(lead_id)
        if not lead:
            return None
        
        for key, value in update_data.items():
            if hasattr(lead, key):
                setattr(lead, key, value)
        
        lead.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(lead)
        logger.info(f"Updated lead: {lead.id}")
        return lead
    
    def delete(self, lead_id: int) -> bool:
        """
        Delete a lead
        
        Args:
            lead_id: Lead ID
            
        Returns:
            True if deleted, False if not found
        """
        lead = self.get_by_id(lead_id)
        if not lead:
            return False
        
        self.db.delete(lead)
        self.db.commit()
        logger.info(f"Deleted lead: {lead_id}")
        return True
    
    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        status: Optional[LeadStatus] = None,
        min_score: Optional[int] = None,
        max_score: Optional[int] = None
    ) -> List[Lead]:
        """
        Get all leads with optional filters
        
        Args:
            skip: Number of records to skip
            limit: Maximum number of records to return
            status: Filter by lead status
            min_score: Minimum total score
            max_score: Maximum total score
            
        Returns:
            List of Lead objects
        """
        query = self.db.query(Lead)
        
        if status:
            query = query.filter(Lead.status == status)
        
        if min_score is not None:
            query = query.filter(Lead.total_score >= min_score)
        
        if max_score is not None:
            query = query.filter(Lead.total_score <= max_score)
        
        return query.order_by(desc(Lead.created_at)).offset(skip).limit(limit).all()
    
    def get_by_status(self, status: LeadStatus, limit: int = 100) -> List[Lead]:
        """Get leads by status"""
        return self.db.query(Lead).filter(
            Lead.status == status
        ).order_by(desc(Lead.total_score), desc(Lead.created_at)).limit(limit).all()
    
    def get_hot_leads(self, limit: int = 50) -> List[Lead]:
        """Get hot leads ordered by score"""
        return self.get_by_status(LeadStatus.HOT, limit)
    
    def get_warm_leads(self, limit: int = 100) -> List[Lead]:
        """Get warm leads"""
        return self.get_by_status(LeadStatus.WARM, limit)
    
    def get_cold_leads(self, limit: int = 100) -> List[Lead]:
        """Get cold leads"""
        return self.get_by_status(LeadStatus.COLD, limit)
    
    def count_by_status(self) -> Dict[str, int]:
        """Get count of leads by status"""
        counts = {}
        for status in LeadStatus:
            count = self.db.query(Lead).filter(Lead.status == status).count()
            counts[status.value] = count
        return counts
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get lead statistics"""
        total = self.db.query(Lead).count()
        status_counts = self.count_by_status()
        
        avg_score = self.db.query(
            self.db.query(Lead.total_score).label('avg_score')
        ).scalar() or 0
        
        # Calculate average score properly
        from sqlalchemy import func
        avg_score_result = self.db.query(func.avg(Lead.total_score)).scalar()
        avg_score = round(avg_score_result, 2) if avg_score_result else 0
        
        return {
            "total_leads": total,
            "status_breakdown": status_counts,
            "average_score": avg_score
        }
