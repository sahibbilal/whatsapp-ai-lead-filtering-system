"""
Main FastAPI application entry point for WhatsApp AI Lead Filtering System
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from frontend.templates import get_app_html
import logging
from loguru import logger
import sys

# Import routers
from whatsapp.webhook import router as webhook_router
from dashboard.api import router as dashboard_router
from dashboard.settings_api import router as settings_router
from dashboard.messages_api import router as messages_router
from dashboard.calls_api import router as calls_router

# Import configuration
import config

# Configure logging
logging.basicConfig(
    level=logging.DEBUG if config.settings.DEBUG else logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

# Remove default handler and add custom one
logger.remove()
logger.add(
    sys.stdout,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>",
    level="DEBUG" if config.settings.DEBUG else "INFO"
)

# Create FastAPI app
app = FastAPI(
    title=config.settings.APP_NAME,
    version=config.settings.APP_VERSION,
    description="WhatsApp AI Lead Filtering System - AI-powered chatbot for lead qualification",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(webhook_router)
app.include_router(dashboard_router)
app.include_router(settings_router)
app.include_router(messages_router)
app.include_router(calls_router)


@app.get("/", response_class=HTMLResponse)
async def root():
    """Root endpoint - redirects to dashboard"""
    return get_app_html()


@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard():
    """Dashboard frontend"""
    return get_app_html()




@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": config.settings.APP_NAME
    }


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "error": "Internal server error",
            "message": str(exc) if config.settings.DEBUG else "An error occurred"
        }
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=config.settings.HOST,
        port=config.settings.PORT,
        reload=config.settings.DEBUG
    )
