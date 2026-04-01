"""
Migrate settings from .env file to database
"""
import sys
import os
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from database.connection import get_db
from database.settings_repository import SettingsRepository
from dotenv import load_dotenv
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def migrate_env_to_db():
    """Migrate environment variables to database settings"""
    # Load .env file
    env_path = project_root / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    else:
        logger.warning(".env file not found. Skipping migration.")
        return
    
    db = next(get_db())
    repo = SettingsRepository(db)
    
    # Define settings to migrate
    settings_map = {
        # WhatsApp settings
        "WHATSAPP_ACCESS_TOKEN": {"category": "whatsapp", "is_sensitive": True},
        "WHATSAPP_PHONE_NUMBER_ID": {"category": "whatsapp", "is_sensitive": False},
        "WHATSAPP_BUSINESS_ACCOUNT_ID": {"category": "whatsapp", "is_sensitive": False},
        "WHATSAPP_APP_ID": {"category": "whatsapp", "is_sensitive": False},
        "WHATSAPP_APP_SECRET": {"category": "whatsapp", "is_sensitive": True},
        "WHATSAPP_VERIFY_TOKEN": {"category": "whatsapp", "is_sensitive": True},
        
        # OpenAI settings
        "OPENAI_API_KEY": {"category": "openai", "is_sensitive": True},
        "OPENAI_MODEL": {"category": "openai", "is_sensitive": False},
        
        # Database settings
        "DATABASE_URL": {"category": "database", "is_sensitive": True},
        
        # Scoring settings
        "SCORE_REQUIREMENT_CLARITY_WEIGHT": {"category": "scoring", "is_sensitive": False},
        "SCORE_BUDGET_WEIGHT": {"category": "scoring", "is_sensitive": False},
        "SCORE_TIMELINE_WEIGHT": {"category": "scoring", "is_sensitive": False},
        "SCORE_AUTHORITY_WEIGHT": {"category": "scoring", "is_sensitive": False},
        "SCORE_HOT_THRESHOLD": {"category": "scoring", "is_sensitive": False},
        "SCORE_WARM_THRESHOLD": {"category": "scoring", "is_sensitive": False},
        
        # Google Sheets settings
        "GOOGLE_SHEETS_CREDENTIALS_FILE": {"category": "google_sheets", "is_sensitive": False},
        "GOOGLE_SHEETS_SPREADSHEET_ID": {"category": "google_sheets", "is_sensitive": False},
    }
    
    migrated_count = 0
    skipped_count = 0
    
    for key, config in settings_map.items():
        value = os.getenv(key)
        
        if not value:
            logger.info(f"Skipping {key} (not set in .env)")
            skipped_count += 1
            continue
        
        # Check if already exists
        existing = repo.get(key)
        if existing:
            logger.info(f"Setting {key} already exists in database, skipping...")
            skipped_count += 1
            continue
        
        # Migrate to database
        try:
            repo.set(
                key=key,
                value=value,
                category=config["category"],
                is_sensitive=config["is_sensitive"],
                description=f"Migrated from .env file"
            )
            logger.info(f"Migrated {key} to database")
            migrated_count += 1
        except Exception as e:
            logger.error(f"Error migrating {key}: {e}")
    
    logger.info(f"\nMigration complete!")
    logger.info(f"Migrated: {migrated_count} settings")
    logger.info(f"Skipped: {skipped_count} settings")


if __name__ == "__main__":
    migrate_env_to_db()
