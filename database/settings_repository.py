"""
Settings repository - CRUD operations for settings
"""
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from database.models import Setting
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class SettingsRepository:
    """Repository for settings data operations"""
    
    def __init__(self, db: Session):
        self.db = db
    
    def get(self, key: str) -> Optional[Setting]:
        """Get setting by key"""
        return self.db.query(Setting).filter(Setting.key == key).first()
    
    def get_value(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get setting value by key"""
        setting = self.get(key)
        return setting.value if setting else default
    
    def set(self, key: str, value: str, category: Optional[str] = None, 
            description: Optional[str] = None, is_sensitive: bool = False) -> Setting:
        """
        Set or update a setting
        
        Args:
            key: Setting key
            value: Setting value
            category: Setting category
            description: Setting description
            is_sensitive: Whether this is a sensitive field (password/secret)
            
        Returns:
            Setting object
        """
        setting = self.get(key)
        
        if setting:
            setting.value = value
            if category:
                setting.category = category
            if description:
                setting.description = description
            setting.is_sensitive = is_sensitive
            setting.updated_at = datetime.utcnow()
        else:
            setting = Setting(
                key=key,
                value=value,
                category=category,
                description=description,
                is_sensitive=is_sensitive
            )
            self.db.add(setting)
        
        self.db.commit()
        self.db.refresh(setting)
        logger.info(f"Setting updated: {key}")
        return setting
    
    def get_all(self, category: Optional[str] = None) -> List[Setting]:
        """Get all settings, optionally filtered by category"""
        query = self.db.query(Setting)
        if category:
            query = query.filter(Setting.category == category)
        return query.all()
    
    def get_by_category(self, category: str) -> Dict[str, str]:
        """Get all settings in a category as a dictionary"""
        settings = self.get_all(category=category)
        return {s.key: s.value for s in settings}
    
    def delete(self, key: str) -> bool:
        """Delete a setting"""
        setting = self.get(key)
        if not setting:
            return False
        
        self.db.delete(setting)
        self.db.commit()
        logger.info(f"Setting deleted: {key}")
        return True
    
    def get_all_dict(self) -> Dict[str, Any]:
        """Get all settings as a dictionary"""
        settings = self.get_all()
        result = {}
        for setting in settings:
            result[setting.key] = {
                "value": setting.value,
                "category": setting.category,
                "description": setting.description,
                "is_sensitive": setting.is_sensitive
            }
        return result
