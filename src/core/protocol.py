"""
Enhanced A2A Protocol Implementation with a2a-sdk integration
"""
import asyncio
import json
import uuid
import time
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, asdict, field
from enum import Enum
import logging

# Try to import from a2a-sdk, fallback to local implementation
try:
    from a2a import (
        A2AAgent as SDKAgent,
        AgentCapability as SDKCapability
    )
    HAS_A2A_SDK = True
except ImportError:
    HAS_A2A_SDK = False
    SDKAgent = None
    SDKCapability = None


class MessageType(Enum):
    """A2A Message types"""
    REQUEST = "request"
    RESPONSE = "response"
    NOTIFICATION = "notification"
    ERROR = "error"


class AgentStatus(Enum):
    """Agent status types"""
    ONLINE = "online"
    OFFLINE = "offline"
    BUSY = "busy"
    ERROR = "error"
    IDLE = "idle"


@dataclass
class A2AMessage:
    """A2A Protocol Message Structure"""
    id: str
    method: str
    params: Dict[str, Any]
    from_agent: str
    to_agent: str
    message_type: MessageType
    timestamp: float
    correlation_id: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert message to dictionary"""
        data = asdict(self)
        data['message_type'] = self.message_type.value
        return data
    
    def to_json(self) -> str:
        """Convert message to JSON string"""
        return json.dumps(self.to_dict(), indent=2)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'A2AMessage':
        """Create message from dictionary"""
        data['message_type'] = MessageType(data['message_type'])
        return cls(**data)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'A2AMessage':
        """Create message from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


@dataclass
class AgentCapability:
    """Agent capability definition"""
    name: str
    description: str
    input_schema: Dict[str, Any]
    output_schema: Dict[str, Any]
    version: str = "1.0"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        return asdict(self)


class A2AAgent:
    """
    A2A Agent wrapper that integrates with a2a-sdk when available
    """
    
    def __init__(
        self,
        agent_id: str,
        name: str,
        description: str,
        port: int = 8000
    ):
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.port = port
        
        self.logger = logging.getLogger(agent_id)
        self.capabilities: Dict[str, AgentCapability] = {}
        self.handlers: Dict[str, Callable] = {}
        self.status = AgentStatus.OFFLINE
        
        # Use SDK if available
        self.sdk_agent = None
        if HAS_A2A_SDK:
            try:
                self.sdk_agent = SDKAgent(
                    agent_id=agent_id,
                    name=name,
                    description=description,
                    port=port
                )
            except Exception as e:
                self.logger.warning(f"Could not initialize SDK agent: {e}")
    
    def register_capability(
        self,
        capability: AgentCapability,
        handler: Callable
    ):
        """Register a capability and its handler"""
        self.capabilities[capability.name] = capability
        self.handlers[capability.name] = handler
        
        # Register with SDK if available
        if self.sdk_agent and HAS_A2A_SDK:
            try:
                sdk_cap = SDKCapability(
                    name=capability.name,
                    description=capability.description,
                    input_schema=capability.input_schema,
                    output_schema=capability.output_schema
                )
                self.sdk_agent.register_capability(sdk_cap, handler)
            except Exception as e:
                self.logger.warning(f"Could not register SDK capability: {e}")
        
        self.logger.info(f"Registered capability: {capability.name}")
    
    def get_agent_card(self) -> Dict[str, Any]:
        """Generate agent card for capability discovery"""
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "description": self.description,
            "status": self.status.value,
            "capabilities": {
                name: cap.to_dict()
                for name, cap in self.capabilities.items()
            },
            "protocol_version": "2.0",
            "sdk_enabled": HAS_A2A_SDK and self.sdk_agent is not None,
            "port": self.port,
            "last_updated": time.time()
        }
    
    async def start(self):
        """Start the agent"""
        self.status = AgentStatus.ONLINE
        
        if self.sdk_agent:
            try:
                await self.sdk_agent.start()
            except Exception as e:
                self.logger.warning(f"SDK agent start failed: {e}")
        
        self.logger.info(f"{self.agent_id} started")
    
    async def stop(self):
        """Stop the agent"""
        self.status = AgentStatus.OFFLINE
        
        if self.sdk_agent:
            try:
                await self.sdk_agent.stop()
            except Exception as e:
                self.logger.warning(f"SDK agent stop failed: {e}")
        
        self.logger.info(f"{self.agent_id} stopped")


class A2AProtocol:
    """Enhanced A2A Protocol handler"""
    
    def __init__(self, agent_id: str, logger: logging.Logger):
        self.agent_id = agent_id
        self.logger = logger
        self.capabilities: Dict[str, AgentCapability] = {}
        self.message_handlers: Dict[str, Callable] = {}
        self.status = AgentStatus.OFFLINE
        self.message_queue = asyncio.Queue()
        self.message_history: List[A2AMessage] = []
        
    def register_capability(
        self,
        capability: AgentCapability,
        handler: Callable
    ):
        """Register a capability and its handler"""
        self.capabilities[capability.name] = capability
        self.message_handlers[capability.name] = handler
        self.logger.info(f"Registered capability: {capability.name}")
    
    def get_agent_card(self) -> Dict[str, Any]:
        """Generate agent card for capability discovery"""
        return {
            "agent_id": self.agent_id,
            "status": self.status.value,
            "capabilities": {
                name: cap.to_dict()
                for name, cap in self.capabilities.items()
            },
            "protocol_version": "2.0",
            "last_updated": time.time()
        }
    
    async def send_message(
        self,
        message: A2AMessage,
        message_broker
    ) -> str:
        """Send A2A message through message broker"""
        if not message.id:
            message.id = str(uuid.uuid4())
        if not message.timestamp:
            message.timestamp = time.time()
        
        self.logger.info(
            f"Sending: {message.method} "
            f"from {message.from_agent} to {message.to_agent}"
        )
        self.message_history.append(message)
        
        await message_broker.route_message(message)
        return message.id
    
    async def receive_message(self) -> Optional[A2AMessage]:
        """Receive message from queue"""
        try:
            message = await asyncio.wait_for(
                self.message_queue.get(),
                timeout=0.1
            )
            self.logger.info(
                f"Received: {message.method} from {message.from_agent}"
            )
            self.message_history.append(message)
            return message
        except asyncio.TimeoutError:
            return None
    
    async def handle_message(
        self,
        message: A2AMessage
    ) -> Optional[A2AMessage]:
        """Handle incoming A2A message"""
        try:
            if message.method in self.message_handlers:
                handler = self.message_handlers[message.method]
                result = await handler(message.params)
                
                # Create response message
                response = A2AMessage(
                    id=str(uuid.uuid4()),
                    method=f"{message.method}_response",
                    params={"result": result, "success": True},
                    from_agent=self.agent_id,
                    to_agent=message.from_agent,
                    message_type=MessageType.RESPONSE,
                    timestamp=time.time(),
                    correlation_id=message.id
                )
                
                return response
            else:
                # Unknown method error
                return A2AMessage(
                    id=str(uuid.uuid4()),
                    method="error",
                    params={
                        "error": f"Unknown method: {message.method}",
                        "success": False
                    },
                    from_agent=self.agent_id,
                    to_agent=message.from_agent,
                    message_type=MessageType.ERROR,
                    timestamp=time.time(),
                    correlation_id=message.id
                )
                
        except Exception as e:
            self.logger.error(f"Error handling message: {e}")
            return A2AMessage(
                id=str(uuid.uuid4()),
                method="error",
                params={"error": str(e), "success": False},
                from_agent=self.agent_id,
                to_agent=message.from_agent,
                message_type=MessageType.ERROR,
                timestamp=time.time(),
                correlation_id=message.id
            )
    
    def set_status(self, status: AgentStatus):
        """Update agent status"""
        self.status = status
        self.logger.info(f"Status changed to: {status.value}")

