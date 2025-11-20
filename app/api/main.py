"""
Main FastAPI application factory
"""

from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.logging import setup_logging, get_logger
from app.core.exceptions import ContentGenerationError
from app.services.agent_service import AgentService
from app.services.content_service import ContentService

from .routes.content import router as content_router
from .routes.agents import router as agent_router
from .routes.health import router as health_router


# Global services
agent_service = None
content_service = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager"""
    global agent_service, content_service
    
    logger = get_logger("api")
    
    try:
        logger.info("Starting Content Generation API...")
        
        # Initialize services
        agent_service = AgentService()
        content_service = ContentService(agent_service)
        
        # Start agent service
        await agent_service.start()
        
        # Store services in app state
        app.state.agent_service = agent_service
        app.state.content_service = content_service
        
        logger.info("Content Generation API started successfully")
        
    except Exception as e:
        logger.error(f"Failed to start API: {e}")
        raise
    
    yield
    
    # Shutdown
    try:
        logger.info("Shutting down Content Generation API...")
        if agent_service:
            await agent_service.stop()
        logger.info("Content Generation API shut down successfully")
    except Exception as e:
        logger.error(f"Error during shutdown: {e}")


def create_app() -> FastAPI:
    """Create and configure FastAPI application"""
    
    # Setup logging
    setup_logging()
    
    # Create FastAPI app
    app = FastAPI(
        title=settings.app_name,
        description="Professional Educational Content Generation API with A2A Protocol",
        version=settings.app_version,
        debug=settings.debug,
        lifespan=lifespan
    )
    
    # Add CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=settings.cors_allow_credentials,
        allow_methods=settings.cors_allow_methods,
        allow_headers=settings.cors_allow_headers,
    )
    
    # Add routers
    app.include_router(
        health_router,
        prefix="/health",
        tags=["Health"]
    )
    
    app.include_router(
        content_router,
        prefix=settings.api_prefix + "/content",
        tags=["Content Generation"]
    )
    
    app.include_router(
        agent_router,
        prefix=settings.api_prefix + "/agents",
        tags=["Agent Management"]
    )
    
    # Mount static files for simple HTML UI
    try:
        app.mount("/ui", StaticFiles(directory="static"), name="static")
    except RuntimeError:
        # Directory doesn't exist, that's okay
        pass
    
    # Global exception handler
    @app.exception_handler(ContentGenerationError)
    async def content_generation_exception_handler(request, exc: ContentGenerationError):
        return JSONResponse(
            status_code=400,
            content={
                "error": {
                    "code": exc.error_code,
                    "message": exc.message,
                    "details": exc.details
                }
            }
        )
    
    # Root endpoint
    @app.get("/")
    async def root():
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "description": "Educational Content Generation API",
            "docs_url": "/docs",
            "health_url": "/health",
            "api_prefix": settings.api_prefix
        }
    
    # A2A Protocol agent card endpoint
    @app.get("/.well-known/agent.json")
    async def get_agent_card_well_known(request: Request):
        """A2A protocol standard agent card endpoint"""
        agent_service = getattr(request.app.state, 'agent_service', None)
        
        if not agent_service or not agent_service.client_agent:
            raise HTTPException(
                status_code=503,
                detail="Agent service not available"
            )
        
        try:
            # Get the client agent card
            agent_card = await agent_service.get_agent_card("client_agent")
            
            if not agent_card:
                # Create a basic agent card
                agent_card = {
                    "agent": {
                        "id": "client_agent",
                        "name": "Content Generation Orchestrator",
                        "description": "Orchestrates educational content generation workflow",
                        "version": settings.app_version,
                        "protocol_version": "2.0"
                    },
                    "capabilities": ["process_content_generation", "orchestrate_workflow"],
                    "endpoints": {
                        "base_url": f"http://localhost:{settings.api_port}",
                        "health": f"http://localhost:{settings.api_port}/health",
                        "api": f"http://localhost:{settings.api_port}{settings.api_prefix}"
                    },
                    "supported_protocols": ["A2A/2.0", "HTTP/1.1", "REST"],
                    "metadata": {
                        "provider": "Content Generation System",
                        "framework": "FastAPI + LangGraph",
                        "llm_provider": "OpenAI",
                        "agent_type": "orchestrator"
                    }
                }
            
            return agent_card
            
        except Exception as e:
            logger = get_logger("api")
            logger.error(f"Error getting agent card: {e}")
            raise HTTPException(
                status_code=500,
                detail=f"Internal server error: {str(e)}"
            )
    
    return app
