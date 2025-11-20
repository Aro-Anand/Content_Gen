"""
Agent Communication Helper for A2A Protocol
"""
import asyncio
import httpx
import json
import uuid
from typing import Dict, Any, Optional, List
from datetime import datetime
import logging


class AgentCommunicator:
    """Helper class for communicating with remote agents via A2A protocol"""
    
    def __init__(self, agent_endpoints: Dict[str, str], timeout: float = 30.0):
        self.agent_endpoints = agent_endpoints
        self.timeout = timeout
        self.logger = logging.getLogger("agent_communicator")
        
    async def check_agent_availability(self, agent_id: str) -> bool:
        """Check if a remote agent is available"""
        if agent_id not in self.agent_endpoints:
            return False
            
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(
                    f"{self.agent_endpoints[agent_id]}/health"
                )
                return response.status_code == 200
        except Exception as e:
            self.logger.debug(f"Agent {agent_id} not available: {e}")
            return False
    
    async def get_agent_capabilities(self, agent_id: str) -> Optional[Dict[str, Any]]:
        """Get agent capabilities via .well-known/agent.json"""
        if agent_id not in self.agent_endpoints:
            return None
            
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                response = await client.get(
                    f"{self.agent_endpoints[agent_id]}/.well-known/agent.json"
                )
                if response.status_code == 200:
                    return response.json()
                return None
        except Exception as e:
            self.logger.debug(f"Could not get capabilities for {agent_id}: {e}")
            return None
    
    async def send_task_to_agent(
        self, 
        agent_id: str, 
        task_data: Dict[str, Any],
        method: str = "process_task"
    ) -> Optional[Dict[str, Any]]:
        """Send a task to a remote agent"""
        if agent_id not in self.agent_endpoints:
            self.logger.error(f"Unknown agent: {agent_id}")
            return None
            
        try:
            # Create A2A protocol message
            message = {
                "id": str(uuid.uuid4()),
                "method": method,
                "params": {
                    "task": task_data,
                    "context": {
                        "timestamp": datetime.now().isoformat(),
                        "from_agent": "client_agent"
                    }
                },
                "from_agent": "client_agent",
                "to_agent": agent_id,
                "message_type": "request",
                "timestamp": datetime.now().isoformat()
            }
            
            self.logger.info(f"Sending task to {agent_id}: {method}")
            
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                # Try the specific API endpoint first
                api_endpoint = f"{self.agent_endpoints[agent_id]}/api/{method.replace('_', '-')}"
                
                try:
                    response = await client.post(api_endpoint, json=task_data)
                    if response.status_code == 200:
                        return response.json()
                except Exception:
                    # Fallback to generic task endpoint
                    pass
                
                # Fallback to generic process endpoint
                process_endpoint = f"{self.agent_endpoints[agent_id]}/api/process"
                response = await client.post(process_endpoint, json=message)
                
                if response.status_code == 200:
                    result = response.json()
                    self.logger.info(f"Received response from {agent_id}")
                    return result
                else:
                    self.logger.error(f"Agent {agent_id} returned status {response.status_code}")
                    return None
                    
        except Exception as e:
            self.logger.error(f"Error communicating with {agent_id}: {e}")
            return None
    
    async def discover_available_agents(self) -> Dict[str, Dict[str, Any]]:
        """Discover all available agents and their capabilities"""
        available_agents = {}
        
        for agent_id, endpoint in self.agent_endpoints.items():
            if await self.check_agent_availability(agent_id):
                capabilities = await self.get_agent_capabilities(agent_id)
                available_agents[agent_id] = {
                    "endpoint": endpoint,
                    "status": "online",
                    "capabilities": capabilities
                }
            else:
                available_agents[agent_id] = {
                    "endpoint": endpoint,
                    "status": "offline",
                    "capabilities": None
                }
        
        return available_agents
    
    async def send_parallel_tasks(
        self, 
        tasks: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """Send multiple tasks to different agents in parallel"""
        async def send_single_task(task_info):
            agent_id = task_info["agent_id"]
            task_data = task_info["task_data"]
            method = task_info.get("method", "process_task")
            
            result = await self.send_task_to_agent(agent_id, task_data, method)
            return {
                "agent_id": agent_id,
                "task_data": task_data,
                "result": result,
                "success": result is not None
            }
        
        # Execute all tasks in parallel
        results = await asyncio.gather(
            *[send_single_task(task) for task in tasks],
            return_exceptions=True
        )
        
        # Handle exceptions
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "agent_id": tasks[i]["agent_id"],
                    "task_data": tasks[i]["task_data"],
                    "result": None,
                    "success": False,
                    "error": str(result)
                })
            else:
                processed_results.append(result)
        
        return processed_results
