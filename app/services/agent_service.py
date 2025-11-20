"""
Agent management and communication service
"""

import asyncio
import time
from datetime import datetime
from typing import Dict, List, Optional, Any
from app.core.config import settings
from app.core.logging import get_logger, setup_agent_logging, setup_communication_logging
from app.core.exceptions import AgentCommunicationError
from app.models.agent_models import AgentCard, AgentHealth, AgentStatus, A2AMessage

# Import existing agent classes
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent.parent))

from src.agents.client_agent.agent_executor import ClientAgent


class AgentService:
    """Service for managing agents and A2A communication"""
    
    def __init__(self):
        self.logger = get_logger("agent_service")
        self.comm_logger = setup_communication_logging()
        
        # Agent instances
        self.client_agent: Optional[ClientAgent] = None
        self.agents: Dict[str, Any] = {}
        
        # Service state
        self.is_running = False
        self.start_time: Optional[datetime] = None
        
        # Communication stats
        self.stats = {
            "messages_sent": 0,
            "messages_received": 0,
            "errors": 0,
            "uptime": 0
        }
    
    async def start(self):
        """Start the agent service"""
        try:
            self.logger.info("Starting Agent Service...")
            
            # Initialize client agent (but don't start HTTP server - we're using FastAPI)
            # The ClientAgent.__init__ will build the workflow automatically via base class
            self.client_agent = ClientAgent()
            
            # Initialize the agent without starting HTTP server
            # Just mark it as running (no HTTP server needed in service mode)
            # The workflow is already built in __init__, we just need to mark it as running
            self.client_agent.is_running = True
            self.client_agent.start_time = time.time()
            
            # Register client agent
            self.agents["client_agent"] = self.client_agent
            
            self.is_running = True
            self.start_time = datetime.now()
            
            self.logger.info("Agent Service started successfully (service mode - no HTTP server)")
            
        except Exception as e:
            self.logger.error(f"Failed to start Agent Service: {e}")
            raise AgentCommunicationError(
                message=f"Failed to start agent service: {e}",
                agent_id="agent_service"
            )
    
    async def stop(self):
        """Stop the agent service"""
        try:
            self.logger.info("Stopping Agent Service...")
            
            # Stop all agents (cleanup HTTP clients and mark as not running)
            for agent_id, agent in self.agents.items():
                try:
                    # Properly stop the agent (this will close HTTP clients)
                    await agent.stop()
                    self.logger.info(f"Stopped agent: {agent_id}")
                except Exception as e:
                    self.logger.error(f"Error stopping agent {agent_id}: {e}")
                    # Fallback: just mark as not running
                    agent.is_running = False
            
            self.is_running = False
            self.logger.info("Agent Service stopped")
            
        except Exception as e:
            self.logger.error(f"Error stopping Agent Service: {e}")
    
    async def list_agents(self) -> Dict[str, Dict[str, Any]]:
        """List all registered agents"""
        agent_list = {}
        
        for agent_id, agent in self.agents.items():
            try:
                agent_list[agent_id] = {
                    "agent_id": agent_id,
                    "name": getattr(agent, 'name', agent_id),
                    "status": "online" if getattr(agent, 'is_running', False) else "offline",
                    "port": getattr(agent, 'port', None),
                    "capabilities": list(getattr(agent, 'capabilities', {}).keys())
                }
            except Exception as e:
                self.logger.error(f"Error getting info for agent {agent_id}: {e}")
                agent_list[agent_id] = {
                    "agent_id": agent_id,
                    "status": "error",
                    "error": str(e)
                }
        
        return agent_list
    
    async def get_agent_card(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent card for specific agent"""
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        
        try:
            # Try to get agent card from the agent
            if hasattr(agent, 'get_agent_card'):
                return await agent.get_agent_card()
            
            # Fallback to basic info
            return {
                "agent_id": agent_id,
                "name": getattr(agent, 'name', agent_id),
                "description": getattr(agent, 'description', f"{agent_id} agent"),
                "status": "online" if getattr(agent, 'is_running', False) else "offline",
                "capabilities": getattr(agent, 'capabilities', {}),
                "protocol_version": "2.0",
                "port": getattr(agent, 'port', None),
                "last_updated": datetime.now(),
                "metadata": {}
            }
            
        except Exception as e:
            self.logger.error(f"Error getting agent card for {agent_id}: {e}")
            return None
    
    async def get_agent_health(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get health status for specific agent"""
        if agent_id not in self.agents:
            return None
        
        agent = self.agents[agent_id]
        
        try:
            is_running = getattr(agent, 'is_running', False)
            
            return {
                "agent_id": agent_id,
                "status": "online" if is_running else "offline",
                "uptime": (datetime.now() - self.start_time).total_seconds() if self.start_time else 0,
                "last_heartbeat": datetime.now(),
                "memory_usage": None,  # Could implement actual monitoring
                "cpu_usage": None,
                "active_workflows": getattr(agent, 'active_workflows_count', 0),
                "total_requests_handled": getattr(agent, 'total_requests', 0),
                "error_count": getattr(agent, 'error_count', 0)
            }
            
        except Exception as e:
            self.logger.error(f"Error getting health for {agent_id}: {e}")
            return None
    
    async def get_all_agent_health(self) -> Dict[str, Dict[str, Any]]:
        """Get health status for all agents"""
        health_data = {}
        
        for agent_id in self.agents.keys():
            health = await self.get_agent_health(agent_id)
            if health:
                health_data[agent_id] = health
        
        return health_data
    
    async def send_message(self, agent_id: str, message_data: Dict[str, Any]) -> Dict[str, Any]:
        """Send message to specific agent"""
        if agent_id not in self.agents:
            raise AgentCommunicationError(
                message=f"Agent {agent_id} not found",
                agent_id=agent_id,
                error_code="AGENT_NOT_FOUND"
            )
        
        agent = self.agents[agent_id]
        
        try:
            # Create A2A message
            message = A2AMessage(
                method=message_data.get("method", "process_task"),
                params=message_data.get("params", {}),
                from_agent="api_service",
                to_agent=agent_id,
                message_type="request"
            )
            
            # Send message (this would need to be implemented based on agent interface)
            if hasattr(agent, 'process_message'):
                response = await agent.process_message(message.dict())
            elif hasattr(agent, 'process_task'):
                response = await agent.process_task(message.params, {})
            else:
                raise AgentCommunicationError(
                    message=f"Agent {agent_id} does not support message processing",
                    agent_id=agent_id,
                    error_code="UNSUPPORTED_OPERATION"
                )
            
            self.stats["messages_sent"] += 1
            
            return {
                "message_id": message.id,
                "response": response
            }
            
        except Exception as e:
            self.stats["errors"] += 1
            self.logger.error(f"Error sending message to {agent_id}: {e}")
            raise AgentCommunicationError(
                message=f"Failed to send message to {agent_id}: {e}",
                agent_id=agent_id
            )
    
    async def get_discovery_info(self) -> Dict[str, Any]:
        """Get agent discovery information"""
        agents_info = {}
        capabilities_summary = {}
        
        for agent_id, agent in self.agents.items():
            agent_card = await self.get_agent_card(agent_id)
            if agent_card:
                agents_info[agent_id] = agent_card
                
                # Summarize capabilities
                for cap_name, cap_info in agent_card.get("capabilities", {}).items():
                    if cap_name not in capabilities_summary:
                        capabilities_summary[cap_name] = []
                    capabilities_summary[cap_name].append(agent_id)
        
        return {
            "timestamp": datetime.now(),
            "total_agents": len(agents_info),
            "agents": agents_info,
            "capabilities_summary": capabilities_summary
        }
    
    async def get_communication_stats(self) -> Dict[str, Any]:
        """Get communication statistics"""
        uptime = (datetime.now() - self.start_time).total_seconds() if self.start_time else 0
        
        return {
            **self.stats,
            "uptime": uptime,
            "agents_count": len(self.agents),
            "service_status": "running" if self.is_running else "stopped"
        }
