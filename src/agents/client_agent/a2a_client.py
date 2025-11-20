"""
A2A Protocol HTTP Client for communicating with remote agents
"""

import asyncio
import json
import uuid
from typing import Dict, Any, Optional, List
import httpx
from datetime import datetime

from src.core.logging_config import get_technical_logger


class A2AClient:
    """HTTP client for A2A protocol communication with remote agents"""
    
    def __init__(self, agent_id: str, timeout: float = 30.0):
        self.agent_id = agent_id
        self.timeout = timeout
        self.logger = get_technical_logger(f"{agent_id}_a2a_client")
        
        # HTTP client with timeout
        self.http_client = httpx.AsyncClient(
            timeout=httpx.Timeout(timeout),
            headers={
                "Content-Type": "application/json",
                "User-Agent": f"A2A-Client/{agent_id}",
                "A2A-Protocol-Version": "2.0"
            }
        )
    
    async def discover_agent(self, agent_url: str) -> Optional[Dict[str, Any]]:
        """Discover an agent's capabilities via .well-known/agent.json"""
        try:
            discovery_url = f"{agent_url}/.well-known/agent.json"
            
            self.logger.log_technical(
                'DEBUG',
                f"Discovering agent at {discovery_url}",
                {'url': discovery_url, 'timeout': self.timeout}
            )
            
            response = await self.http_client.get(discovery_url)
            
            if response.status_code == 200:
                agent_card = response.json()
                
                self.logger.log_technical(
                    'INFO',
                    f"Agent discovered successfully",
                    {
                        'url': discovery_url,
                        'agent_id': agent_card.get('agent', {}).get('id', 'unknown'),
                        'capabilities': len(agent_card.get('capabilities', []))
                    }
                )
                
                return agent_card
            else:
                self.logger.log_technical(
                    'WARNING',
                    f"Agent discovery failed",
                    {'url': discovery_url, 'status_code': response.status_code}
                )
                return None
                
        except Exception as e:
            self.logger.log_technical(
                'ERROR',
                f"Agent discovery error: {e}",
                {'url': agent_url, 'error': str(e)}
            )
            return None
    
    async def send_task_to_agent(
        self, 
        agent_url: str, 
        task: Dict[str, Any],
        context: Dict[str, Any] = None
    ) -> Optional[Dict[str, Any]]:
        """Send a task to a remote agent using A2A protocol"""
        try:
            # Create A2A message
            message = {
                "id": str(uuid.uuid4()),
                "method": "process_task",
                "params": {
                    "task": task,
                    "context": context or {}
                },
                "from_agent": self.agent_id,
                "to_agent": agent_url.split('/')[-1] if '/' in agent_url else "unknown",
                "message_type": "request",
                "timestamp": datetime.now().isoformat(),
                "correlation_id": None,
                "metadata": {
                    "protocol_version": "2.0",
                    "transport": "HTTP"
                }
            }
            
            # Send to agent's API endpoint
            api_url = f"{agent_url}/api/process"
            
            self.logger.log_technical(
                'DEBUG',
                f"Sending task to agent",
                {
                    'url': api_url,
                    'message_id': message['id'],
                    'task_type': task.get('type', 'unknown'),
                    'from_agent': self.agent_id
                }
            )
            
            response = await self.http_client.post(api_url, json=message)
            
            if response.status_code == 200:
                result = response.json()
                
                self.logger.log_technical(
                    'INFO',
                    f"Task completed successfully",
                    {
                        'url': api_url,
                        'message_id': message['id'],
                        'status': result.get('status', 'unknown'),
                        'execution_time': response.elapsed.total_seconds() if hasattr(response, 'elapsed') else 0
                    }
                )
                
                return result
            else:
                self.logger.log_technical(
                    'ERROR',
                    f"Task failed with HTTP error",
                    {
                        'url': api_url,
                        'status_code': response.status_code,
                        'response': response.text[:200]
                    }
                )
                return None
                
        except Exception as e:
            self.logger.log_technical(
                'ERROR',
                f"Task communication error: {e}",
                {'url': agent_url, 'error': str(e)}
            )
            return None
    
    async def check_agent_health(self, agent_url: str) -> bool:
        """Check if an agent is healthy and responsive"""
        try:
            health_url = f"{agent_url}/health"
            response = await self.http_client.get(health_url)
            
            if response.status_code == 200:
                health_data = response.json()
                is_healthy = health_data.get('status') == 'healthy'
                
                self.logger.log_technical(
                    'DEBUG',
                    f"Agent health check",
                    {
                        'url': health_url,
                        'healthy': is_healthy,
                        'agent_id': health_data.get('agent_id', 'unknown')
                    }
                )
                
                return is_healthy
            else:
                return False
                
        except Exception:
            return False
    
    async def discover_all_agents(self, agent_endpoints: Dict[str, str]) -> Dict[str, Dict[str, Any]]:
        """Discover all agents and their capabilities"""
        discovered = {}
        
        self.logger.log_technical(
            'INFO',
            f"Starting agent discovery",
            {'total_endpoints': len(agent_endpoints)}
        )
        
        # Discover agents in parallel
        tasks = []
        for agent_id, url in agent_endpoints.items():
            task = asyncio.create_task(
                self._discover_single_agent(agent_id, url)
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Process results
        for i, (agent_id, url) in enumerate(agent_endpoints.items()):
            result = results[i]
            if isinstance(result, Exception):
                discovered[agent_id] = {
                    "url": url,
                    "status": "error",
                    "error": str(result)
                }
            else:
                discovered[agent_id] = result
        
        online_count = len([a for a in discovered.values() if a.get('status') == 'online'])
        
        self.logger.log_technical(
            'INFO',
            f"Agent discovery completed",
            {
                'total_agents': len(discovered),
                'online_agents': online_count,
                'offline_agents': len(discovered) - online_count
            }
        )
        
        return discovered
    
    async def _discover_single_agent(self, agent_id: str, url: str) -> Dict[str, Any]:
        """Discover a single agent"""
        # Check health first
        is_healthy = await self.check_agent_health(url)
        
        if not is_healthy:
            return {
                "agent_id": agent_id,
                "url": url,
                "status": "offline"
            }
        
        # Get agent card
        agent_card = await self.discover_agent(url)
        
        if agent_card:
            return {
                "agent_id": agent_id,
                "url": url,
                "status": "online",
                "card": agent_card,
                "capabilities": agent_card.get('capabilities', [])
            }
        else:
            return {
                "agent_id": agent_id,
                "url": url,
                "status": "error"
            }
    
    async def close(self):
        """Close the HTTP client"""
        await self.http_client.aclose()
    
    async def __aenter__(self):
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
