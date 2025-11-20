"""
Agent management endpoints
"""

from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Request
from app.models.agent_models import AgentCard, AgentHealth
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger("agent_api")


@router.get("/")
async def list_agents(app_request: Request):
    """List all registered agents"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        agents = await agent_service.list_agents()
        return {
            "status": "success",
            "agents": agents,
            "total": len(agents)
        }
        
    except Exception as e:
        logger.error(f"Error listing agents: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/{agent_id}/card", response_model=AgentCard)
async def get_agent_card(agent_id: str, app_request: Request):
    """Get agent card (capabilities and metadata)"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        agent_card = await agent_service.get_agent_card(agent_id)
        
        if not agent_card:
            raise HTTPException(
                status_code=404,
                detail=f"Agent {agent_id} not found"
            )
        
        return agent_card
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent card: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/{agent_id}/health", response_model=AgentHealth)
async def get_agent_health(agent_id: str, app_request: Request):
    """Get agent health status"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        health = await agent_service.get_agent_health(agent_id)
        
        if not health:
            raise HTTPException(
                status_code=404,
                detail=f"Agent {agent_id} not found"
            )
        
        return health
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting agent health: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.post("/{agent_id}/message")
async def send_message_to_agent(
    agent_id: str,
    message_data: Dict[str, Any],
    app_request: Request
):
    """Send a direct message to an agent"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        result = await agent_service.send_message(agent_id, message_data)
        
        return {
            "status": "success",
            "message_id": result.get("message_id"),
            "response": result.get("response")
        }
        
    except Exception as e:
        logger.error(f"Error sending message to agent: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/discovery")
async def agent_discovery(app_request: Request):
    """Agent discovery endpoint - returns all agent capabilities"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        discovery_info = await agent_service.get_discovery_info()
        
        return {
            "protocol_version": "A2A v2.0",
            "discovery_timestamp": discovery_info.get("timestamp"),
            "total_agents": discovery_info.get("total_agents", 0),
            "agents": discovery_info.get("agents", {}),
            "capabilities_summary": discovery_info.get("capabilities_summary", {})
        }
        
    except Exception as e:
        logger.error(f"Error in agent discovery: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/communication/stats")
async def get_communication_stats(app_request: Request):
    """Get A2A communication statistics"""
    
    agent_service = getattr(app_request.app.state, 'agent_service', None)
    
    if not agent_service:
        raise HTTPException(
            status_code=503,
            detail="Agent service not available"
        )
    
    try:
        stats = await agent_service.get_communication_stats()
        
        return {
            "status": "success",
            "statistics": stats
        }
        
    except Exception as e:
        logger.error(f"Error getting communication stats: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )
