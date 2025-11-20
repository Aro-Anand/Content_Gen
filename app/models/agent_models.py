"""
Agent-related data models for A2A Protocol
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum
import uuid


class AgentStatus(str, Enum):
    """Agent status enumeration"""
    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"
    ERROR = "error"
    IDLE = "idle"


class MessageType(str, Enum):
    """A2A message type enumeration"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


class AgentCapability(BaseModel):
    """Agent capability definition"""
    name: str = Field(..., description="Capability name")
    description: str = Field(..., description="Capability description")
    input_schema: Dict[str, Any] = Field(..., description="Input parameter schema")
    output_schema: Dict[str, Any] = Field(..., description="Output schema")
    version: str = Field("1.0", description="Capability version")
    
    class Config:
        json_schema_extra = {
            "example": {
                "name": "generate_content",
                "description": "Generate educational content for a specific topic",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "subject": {"type": "string"},
                        "topic": {"type": "string"},
                        "grade": {"type": "string"}
                    },
                    "required": ["subject", "topic", "grade"]
                },
                "output_schema": {
                    "type": "object",
                    "properties": {
                        "content": {"type": "string"},
                        "status": {"type": "string"}
                    }
                },
                "version": "1.0"
            }
        }


class AgentCard(BaseModel):
    """Agent discovery card"""
    agent_id: str = Field(..., description="Unique agent identifier")
    name: str = Field(..., description="Human-readable agent name")
    description: str = Field(..., description="Agent description")
    status: AgentStatus = Field(..., description="Current agent status")
    capabilities: Dict[str, AgentCapability] = Field(..., description="Available capabilities")
    protocol_version: str = Field("2.0", description="A2A protocol version")
    port: int = Field(..., description="Agent port number")
    last_updated: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "agent_id": "content_generator_agent",
                "name": "Content Generator Agent",
                "description": "Generates educational content for various subjects",
                "status": "online",
                "capabilities": {
                    "generate_content": {
                        "name": "generate_content",
                        "description": "Generate educational content",
                        "input_schema": {"type": "object"},
                        "output_schema": {"type": "object"},
                        "version": "1.0"
                    }
                },
                "protocol_version": "2.0",
                "port": 8003,
                "last_updated": "2024-11-19T14:30:56.789Z",
                "metadata": {}
            }
        }


class A2AMessage(BaseModel):
    """A2A Protocol message"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique message ID")
    method: str = Field(..., description="Method to invoke")
    params: Dict[str, Any] = Field(..., description="Method parameters")
    from_agent: str = Field(..., description="Source agent ID")
    to_agent: str = Field(..., description="Target agent ID")
    message_type: MessageType = Field(..., description="Message type")
    timestamp: datetime = Field(default_factory=datetime.now, description="Message timestamp")
    correlation_id: Optional[str] = Field(None, description="Correlation ID for request-response pairing")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")
    
    class Config:
        json_schema_extra = {
            "example": {
                "id": "msg_123e4567-e89b-12d3-a456-426614174000",
                "method": "generate_content",
                "params": {
                    "subject": "Mathematics",
                    "topic": "Real Numbers",
                    "grade": "Grade 10"
                },
                "from_agent": "client_agent",
                "to_agent": "content_generator_agent",
                "message_type": "request",
                "timestamp": "2024-11-19T14:30:56.789Z",
                "correlation_id": None,
                "metadata": {}
            }
        }


class WorkflowStatus(BaseModel):
    """Workflow status model"""
    workflow_id: str
    status: str = Field(..., description="Workflow status")
    start_time: datetime
    end_time: Optional[datetime] = None
    execution_time: Optional[float] = None
    steps_completed: int = 0
    total_steps: int = 0
    current_step: str = ""
    error_message: Optional[str] = None
    
    class Config:
        json_schema_extra = {
            "example": {
                "workflow_id": "workflow_1732023456789",
                "status": "running",
                "start_time": "2024-11-19T14:30:56.789Z",
                "end_time": None,
                "execution_time": None,
                "steps_completed": 2,
                "total_steps": 5,
                "current_step": "Generating content sections",
                "error_message": None
            }
        }


class AgentHealth(BaseModel):
    """Agent health status"""
    agent_id: str
    status: AgentStatus
    uptime: float = Field(..., description="Uptime in seconds")
    last_heartbeat: datetime
    memory_usage: Optional[float] = Field(None, description="Memory usage in MB")
    cpu_usage: Optional[float] = Field(None, description="CPU usage percentage")
    active_workflows: int = 0
    total_requests_handled: int = 0
    error_count: int = 0
    
    class Config:
        json_schema_extra = {
            "example": {
                "agent_id": "content_generator_agent",
                "status": "online",
                "uptime": 3600.5,
                "last_heartbeat": "2024-11-19T14:30:56.789Z",
                "memory_usage": 128.5,
                "cpu_usage": 15.2,
                "active_workflows": 2,
                "total_requests_handled": 145,
                "error_count": 0
            }
        }
