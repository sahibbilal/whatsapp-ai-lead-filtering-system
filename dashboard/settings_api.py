"""
Settings API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional, Dict, Any
from pydantic import BaseModel
from database.connection import get_db
from database.settings_repository import SettingsRepository
import logging

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/settings", tags=["settings"])


class SettingCreate(BaseModel):
    key: str
    value: str
    category: Optional[str] = None
    description: Optional[str] = None
    is_sensitive: bool = False


class SettingUpdate(BaseModel):
    value: str
    category: Optional[str] = None
    description: Optional[str] = None
    is_sensitive: Optional[bool] = None


@router.get("")
async def get_all_settings(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """Get all settings, optionally filtered by category"""
    repo = SettingsRepository(db)
    
    if category:
        settings = repo.get_all(category=category)
    else:
        settings = repo.get_all()
    
    return {
        "settings": [
            {
                "id": s.id,
                "key": s.key,
                "value": "***" if s.is_sensitive else s.value,
                "category": s.category,
                "description": s.description,
                "is_sensitive": s.is_sensitive,
                "created_at": s.created_at.isoformat() if s.created_at else None,
                "updated_at": s.updated_at.isoformat() if s.updated_at else None
            }
            for s in settings
        ]
    }


@router.get("/{key}")
async def get_setting(key: str, db: Session = Depends(get_db)):
    """Get a specific setting by key"""
    repo = SettingsRepository(db)
    setting = repo.get(key)
    
    if not setting:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")
    
    return {
        "id": setting.id,
        "key": setting.key,
        "value": "***" if setting.is_sensitive else setting.value,
        "category": setting.category,
        "description": setting.description,
        "is_sensitive": setting.is_sensitive,
        "created_at": setting.created_at.isoformat() if setting.created_at else None,
        "updated_at": setting.updated_at.isoformat() if setting.updated_at else None
    }


@router.post("")
async def create_setting(setting_data: SettingCreate, db: Session = Depends(get_db)):
    """Create a new setting"""
    repo = SettingsRepository(db)
    
    # Check if setting already exists
    existing = repo.get(setting_data.key)
    if existing:
        raise HTTPException(status_code=400, detail=f"Setting '{setting_data.key}' already exists")
    
    setting = repo.set(
        key=setting_data.key,
        value=setting_data.value,
        category=setting_data.category,
        description=setting_data.description,
        is_sensitive=setting_data.is_sensitive
    )
    
    return {
        "id": setting.id,
        "key": setting.key,
        "value": "***" if setting.is_sensitive else setting.value,
        "category": setting.category,
        "message": "Setting created successfully"
    }


@router.put("/{key}")
async def update_setting(key: str, setting_data: SettingUpdate, db: Session = Depends(get_db)):
    """Update a setting"""
    repo = SettingsRepository(db)
    setting = repo.get(key)
    
    if not setting:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")
    
    # Update fields
    update_data = {"value": setting_data.value}
    if setting_data.category is not None:
        update_data["category"] = setting_data.category
    if setting_data.description is not None:
        update_data["description"] = setting_data.description
    if setting_data.is_sensitive is not None:
        update_data["is_sensitive"] = setting_data.is_sensitive
    
    setting = repo.set(
        key=key,
        value=setting_data.value,
        category=setting_data.category or setting.category,
        description=setting_data.description or setting.description,
        is_sensitive=setting_data.is_sensitive if setting_data.is_sensitive is not None else setting.is_sensitive
    )
    
    return {
        "id": setting.id,
        "key": setting.key,
        "value": "***" if setting.is_sensitive else setting.value,
        "category": setting.category,
        "message": "Setting updated successfully"
    }


@router.delete("/{key}")
async def delete_setting(key: str, db: Session = Depends(get_db)):
    """Delete a setting"""
    repo = SettingsRepository(db)
    success = repo.delete(key)
    
    if not success:
        raise HTTPException(status_code=404, detail=f"Setting '{key}' not found")
    
    return {"message": f"Setting '{key}' deleted successfully"}


@router.get("/category/{category}")
async def get_settings_by_category(category: str, db: Session = Depends(get_db)):
    """Get all settings in a category"""
    repo = SettingsRepository(db)
    settings_dict = repo.get_by_category(category)
    
    return {
        "category": category,
        "settings": settings_dict
    }
