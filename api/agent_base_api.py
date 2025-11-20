"""
Base Agent API - Common functionality for all A2A agent HTTP services
"""
import os
import json
from typing import Dict, Any, Optional
from pathlib import Path
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import our logging
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logging_config import get_technical_logger


class AgentCard(BaseModel):
    """A2A Agent Card structure"""
    agent: Dict[str, Any]
    capabilities: list
    endpoints: Dict[str, str]
    supported_protocols: list
    metadata: Dict[str, Any]


class BaseAgentAPI:
    """Base class for A2A agent HTTP APIs"""

    def __init__(self, agent_class, agent_config: Dict[str, Any]):
        self.agent_class = agent_class
        self.agent_config = agent_config
        self.agent_instance = None
        self.logger = get_technical_logger(f"{agent_config['agent_id']}_api")

        # Create FastAPI app
        self.app = FastAPI(
            title=f"{agent_config['name']} API",
            description=f"API for {agent_config['description']}",
            version="1.0.0",
            lifespan=self._lifespan
        )

        # Add CORS
        self.app.add_middleware(
            CORSMiddleware,
            allow_origins=["*"],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

        # Add common routes
        self._add_common_routes()

    @asynccontextmanager
    async def _lifespan(self, app: FastAPI):
        """Handle application lifespan"""
        try:
            self.logger.log_technical('INFO', f"Starting {self.agent_config['agent_id']} API")

            # Initialize agent
            self.agent_instance = self.agent_class()
            await self.agent_instance.start()

            self.logger.log_technical('INFO', f"{self.agent_config['agent_id']} API started successfully")

        except Exception as e:
            self.logger.log_technical('ERROR', f"Failed to start {self.agent_config['agent_id']} API: {e}")
            raise

        yield

        # Shutdown
        if self.agent_instance:
            await self.agent_instance.stop()
        self.logger.log_technical('INFO', f"{self.agent_config['agent_id']} API stopped")

    def _add_common_routes(self):
        """Add common routes to all agents"""

        @self.app.get("/health")
        async def health_check():
            """Health check endpoint"""
            return {
                "status": "healthy" if self.agent_instance and self.agent_instance.is_running else "unhealthy",
                "agent_id": self.agent_config["agent_id"],
                "timestamp": datetime.now().isoformat()
            }

        @self.app.get("/.well-known/agent.json")
        async def get_agent_card() -> Dict[str, Any]:
            """A2A protocol agent card endpoint"""
            if not self.agent_instance:
                raise HTTPException(status_code=503, detail="Agent not initialized")

            agent_card = {
                "agent": {
                    "id": self.agent_config["agent_id"],
                    "name": self.agent_config["name"],
                    "description": self.agent_config["description"],
                    "version": "1.0.0",
                    "protocol_version": "2.0"
                },
                "capabilities": list(self.agent_instance.a2a_agent.capabilities.keys()) if self.agent_instance.a2a_agent else [],
                "endpoints": {
                    "base_url": f"http://localhost:{self.agent_config['port']}",
                    "health": f"http://localhost:{self.agent_config['port']}/health",
                    "capabilities": f"http://localhost:{self.agent_config['port']}/capabilities"
                },
                "supported_protocols": ["A2A/2.0", "HTTP/1.1"],
                "metadata": {
                    "provider": "Content Generation System",
                    "framework": "LangGraph + FastAPI",
                    "llm_provider": "OpenAI",
                    "agent_type": self.agent_config.get("agent_type", "specialized")
                }
            }

            self.logger.log_technical(
                'INFO',
                f"Agent card requested for {self.agent_config['agent_id']}",
                {
                    'agent_id': self.agent_config['agent_id'],
                    'capabilities_count': len(agent_card['capabilities'])
                }
            )

            return agent_card

        @self.app.get("/capabilities")
        async def get_capabilities():
            """Get agent capabilities"""
            if not self.agent_instance:
                raise HTTPException(status_code=503, detail="Agent not initialized")

            return {
                "agent_id": self.agent_config["agent_id"],
                "capabilities": list(self.agent_instance.a2a_agent.capabilities.keys()) if self.agent_instance.a2a_agent else []
            }

        @self.app.post("/api/process")
        async def process_task(message: Dict[str, Any]):
            """
            A2A Protocol task processing endpoint
            Accepts A2A protocol messages and routes them to the agent's process_task method
            """
            if not self.agent_instance:
                raise HTTPException(status_code=503, detail="Agent not initialized")
            
            message_id = message.get('id', 'unknown')
            task_type = message.get("params", {}).get("task", {}).get("type", "unknown")
            
            try:
                self.logger.log_technical(
                    'INFO',
                    f"Received A2A task request",
                    {
                        'message_id': message_id,
                        'method': message.get('method', 'unknown'),
                        'from_agent': message.get('from_agent', 'unknown'),
                        'task_type': task_type,
                        'agent_id': self.agent_config["agent_id"]
                    }
                )
                
                # Extract task and context from A2A message
                params = message.get("params", {})
                task = params.get("task", {})
                context = params.get("context", {})
                
                self.logger.log_technical(
                    'DEBUG',
                    f"Processing task details",
                    {
                        'message_id': message_id,
                        'task': task,
                        'context_keys': list(context.keys()) if isinstance(context, dict) else []
                    }
                )
                
                # Process task through agent
                result = await self.agent_instance.process_task(task, context)
                
                # Log result summary
                result_summary = {}
                if isinstance(result, dict):
                    result_summary = {
                        'result_keys': list(result.keys()),
                        'status': result.get('status', 'unknown'),
                        'has_content': 'content' in result or 'latex_content' in result or 'subtopics' in result
                    }
                    # Add specific metrics based on task type
                    if task_type == "analyze_subject" and 'subtopics' in result:
                        result_summary['subtopics_count'] = len(result.get('subtopics', []))
                    elif task_type == "generate_content" and 'content' in result:
                        result_summary['content_length'] = len(result.get('content', ''))
                    elif task_type == "convert_to_latex" and 'latex_content' in result:
                        result_summary['latex_length'] = len(result.get('latex_content', ''))
                
                # Return A2A protocol response
                response = {
                    "id": message_id,
                    "status": "success",
                    "result": result,
                    "from_agent": self.agent_config["agent_id"],
                    "to_agent": message.get("from_agent", "unknown"),
                    "message_type": "response",
                    "timestamp": datetime.now().isoformat(),
                    "correlation_id": message.get("correlation_id"),
                    "metadata": {
                        "protocol_version": "2.0",
                        "transport": "HTTP"
                    }
                }
                
                self.logger.log_technical(
                    'INFO',
                    f"Task processed successfully",
                    {
                        'message_id': message_id,
                        'task_type': task_type,
                        'agent_id': self.agent_config["agent_id"],
                        **result_summary
                    }
                )
                
                return response
                
            except Exception as e:
                import traceback
                error_trace = traceback.format_exc()
                
                self.logger.log_technical(
                    'ERROR',
                    f"Task processing error: {e}",
                    {
                        'message_id': message_id,
                        'task_type': task_type,
                        'error': str(e),
                        'error_type': type(e).__name__,
                        'traceback': error_trace
                    }
                )
                
                # Return error response in A2A format
                error_response = {
                    "id": message_id,
                    "status": "error",
                    "error": {
                        "code": "PROCESSING_ERROR",
                        "message": str(e)
                    },
                    "from_agent": self.agent_config["agent_id"],
                    "to_agent": message.get("from_agent", "unknown"),
                    "message_type": "error",
                    "timestamp": datetime.now().isoformat(),
                    "correlation_id": message.get("correlation_id")
                }
                
                raise HTTPException(status_code=500, detail=error_response)

    def add_agent_specific_routes(self):
        """Override this method to add agent-specific routes"""
        pass
