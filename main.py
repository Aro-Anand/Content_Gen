"""
Main entry point for the Content Generation API
"""

import uvicorn
from app.api.main import create_app
from app.core.config import settings

# Create FastAPI application
app = create_app()

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug,
        log_level="info"
    )
