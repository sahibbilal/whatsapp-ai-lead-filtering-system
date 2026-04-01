"""
Configuration management for WhatsApp AI Lead Filtering System
"""
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "WhatsApp AI Lead Filtering System"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # WhatsApp Business API
    WHATSAPP_ACCESS_TOKEN: Optional[str] = None
    WHATSAPP_PHONE_NUMBER_ID: Optional[str] = None
    WHATSAPP_BUSINESS_ACCOUNT_ID: Optional[str] = None
    WHATSAPP_APP_ID: Optional[str] = None
    WHATSAPP_APP_SECRET: Optional[str] = None
    WHATSAPP_VERIFY_TOKEN: Optional[str] = "dev_verify_token"  # For webhook verification
    
    # OpenAI API
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_MODEL: str = "gpt-4"
    
    # Database
    DATABASE_URL: Optional[str] = "sqlite:///./whatsapp_leads.db"  # Default to SQLite for development
    DB_HOST: Optional[str] = None
    DB_PORT: Optional[int] = 5432
    DB_NAME: Optional[str] = None
    DB_USER: Optional[str] = None
    DB_PASSWORD: Optional[str] = None
    
    # Google Sheets API
    GOOGLE_SHEETS_CREDENTIALS_FILE: Optional[str] = None
    GOOGLE_SHEETS_SPREADSHEET_ID: Optional[str] = None
    
    # Webhook
    WEBHOOK_URL: Optional[str] = None
    WEBHOOK_SECRET: Optional[str] = None
    
    # Lead Scoring Configuration
    SCORE_REQUIREMENT_CLARITY_WEIGHT: int = 25
    SCORE_BUDGET_WEIGHT: int = 25
    SCORE_TIMELINE_WEIGHT: int = 25
    SCORE_AUTHORITY_WEIGHT: int = 25
    SCORE_HOT_THRESHOLD: int = 75
    SCORE_WARM_THRESHOLD: int = 50
    
    # Conversation Settings
    CONVERSATION_TIMEOUT_MINUTES: int = 30
    MAX_CONVERSATION_HISTORY: int = 50
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"  # Ignore extra fields in .env file
    )


# Global settings instance
settings = Settings()
