"""
Health check endpoints
"""

from datetime import datetime
from fastapi import APIRouter, Request
from app.core.config import settings
from app.models.agent_models import AgentHealth

router = APIRouter()


@router.get("/")
async def health_check():
    """Basic health check"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": settings.app_version,
        "service": settings.app_name
    }


@router.get("/detailed")
async def detailed_health_check(request: Request):
    """Detailed health check including agent status"""
    
    agent_service = getattr(request.app.state, 'agent_service', None)
    
    health_data = {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": settings.app_version,
        "service": settings.app_name,
        "uptime": "unknown",
        "agents": {}
    }
    
    if agent_service:
        try:
            # Get agent health information
            agent_health = await agent_service.get_all_agent_health()
            health_data["agents"] = agent_health
            
            # Determine overall status
            offline_agents = [
                agent_id for agent_id, health in agent_health.items() 
                if health.get("status") != "online"
            ]
            
            if offline_agents:
                health_data["status"] = "degraded"
                health_data["offline_agents"] = offline_agents
                
        except Exception as e:
            health_data["status"] = "unhealthy"
            health_data["error"] = str(e)
    
    return health_data


@router.get("/agents")
async def agents_health(request: Request):
    """Agent-specific health information"""
    
    agent_service = getattr(request.app.state, 'agent_service', None)
    
    if not agent_service:
        return {
            "status": "error",
            "message": "Agent service not available"
        }
    
    try:
        agent_health = await agent_service.get_all_agent_health()
        return {
            "status": "success",
            "agents": agent_health,
            "total_agents": len(agent_health),
            "online_agents": len([
                h for h in agent_health.values() 
                if h.get("status") == "online"
            ])
        }
    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
