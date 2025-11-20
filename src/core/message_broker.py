"""
Message Broker for A2A Protocol Communication with enhanced logging
"""
import asyncio
import json
import time
from typing import Dict, Any, List, Optional
from datetime import datetime
import logging

from .protocol import A2AMessage, A2AProtocol
from .logging_config import get_technical_logger, get_communication_logger


class MessageBroker:
    """
    Enhanced message broker for routing A2A messages between agents
    with comprehensive logging and monitoring
    """
    
    def __init__(self, logger: Optional[logging.Logger] = None):
        self.logger = logger or logging.getLogger("message_broker")
        self.agents: Dict[str, A2AProtocol] = {}
        self.message_history: List[Dict[str, Any]] = []
        self.running = False
        self.start_time: Optional[float] = None
        
        # Enhanced logging
        self.tech_logger = get_technical_logger("message_broker")
        self.comm_logger = get_communication_logger()
        
        # Statistics
        self.stats = {
            "messages_routed": 0,
            "messages_failed": 0,
            "agents_registered": 0,
            "total_bytes_transferred": 0
        }
        
        # Log broker initialization
        self.tech_logger.log_technical(
            'INFO',
            "Message Broker initializing",
            {
                'protocol': 'A2A v2.0',
                'message_format': 'JSON-RPC',
                'transport': 'In-Memory Queues',
                'features': ['async', 'correlation_tracking', 'broadcast', 'agent_discovery']
            }
        )
    
    def _setup_comm_logger(self):
        """Setup communication logger for A2A messages"""
        comm_logger = logging.getLogger("a2a_communication")
        comm_logger.setLevel(logging.INFO)
        
        handler = logging.FileHandler("logs/communication/a2a_communication.log")
        handler.setFormatter(
            logging.Formatter('%(message)s')  # JSON only
        )
        comm_logger.addHandler(handler)
        
        self.comm_logger = comm_logger
    
    def register_agent(self, agent_id: str, protocol: A2AProtocol):
        """Register an agent with the message broker"""
        self.agents[agent_id] = protocol
        self.stats["agents_registered"] += 1
        
        # Get agent capabilities
        agent_card = protocol.get_agent_card()
        
        # Log registration with technical details
        self.tech_logger.log_technical(
            'INFO',
            f"Agent registered: {agent_id}",
            {
                'agent_id': agent_id,
                'capabilities': list(protocol.capabilities.keys()),
                'protocol_version': agent_card.get('protocol_version', '2.0'),
                'total_agents': len(self.agents),
                'message_queue_size': protocol.message_queue.qsize() if hasattr(protocol.message_queue, 'qsize') else 0
            }
        )
        
        # Log to communication log with network info
        self.comm_logger.log_agent_registration(
            agent_id=agent_id,
            agent_info={
                'status': protocol.status.value,
                'capabilities': list(protocol.capabilities.keys()),
                'protocol_version': agent_card.get('protocol_version', '2.0')
            },
            network_info={
                'transport': 'In-Memory Queue',
                'queue_type': 'asyncio.Queue',
                'registered_at': time.time()
            }
        )
        
        self.logger.info(f"Registered agent: {agent_id}")
    
    def unregister_agent(self, agent_id: str):
        """Unregister an agent from the message broker"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            self.logger.info(f"Unregistered agent: {agent_id}")
            
            # Log to communication log
            self.comm_logger.info(json.dumps({
                "event": "agent_unregistered",
                "agent_id": agent_id,
                "timestamp": time.time(),
                "total_agents": len(self.agents)
            }))
    
    async def route_message(self, message: A2AMessage):
        """Route message to target agent with comprehensive logging"""
        # Calculate message size
        message_json = message.to_json()
        message_bytes = len(message_json.encode('utf-8'))
        self.stats["total_bytes_transferred"] += message_bytes
        
        # Prepare detailed message log
        message_log = {
            "event": "message_routed",
            "timestamp": message.timestamp,
            "message_id": message.id,
            "from_agent": message.from_agent,
            "to_agent": message.to_agent,
            "method": message.method,
            "message_type": message.message_type.value,
            "correlation_id": message.correlation_id,
            "params_summary": self._summarize_params(message.params)
        }
        
        self.message_history.append(message_log)
        self.stats["messages_routed"] += 1
        
        # Log communication with technical details
        self.tech_logger.log_agent_communication(
            event='message_route',
            from_agent=message.from_agent,
            to_agent=message.to_agent,
            method=message.method,
            message_format='JSON-RPC',
            transport='In-Memory Queue',
            details={
                'message_id': message.id,
                'message_type': message.message_type.value,
                'correlation_id': message.correlation_id,
                'message_size_bytes': message_bytes,
                'encoding': 'UTF-8',
                'compression': None,
                'priority': 'normal'
            }
        )
        
        # Log to dedicated communication log
        self.comm_logger.log_message(
            event_type='message_routed',
            message_data={
                'id': message.id,
                'from': message.from_agent,
                'to': message.to_agent,
                'method': message.method,
                'type': message.message_type.value,
                'correlation_id': message.correlation_id,
                'timestamp': message.timestamp
            },
            transport_info={
                'protocol': 'A2A v2.0',
                'transport': 'In-Memory Queue',
                'format': 'JSON-RPC',
                'encoding': 'UTF-8',
                'size_bytes': message_bytes,
                'route': f'{message.from_agent} -> {message.to_agent}'
            }
        )
        
        self.logger.info(
            f"Routing {message.id}: "
            f"{message.from_agent} -> {message.to_agent} "
            f"[{message.method}] ({message_bytes} bytes)"
        )
        
        # Route to target agent
        if message.to_agent in self.agents:
            target_protocol = self.agents[message.to_agent]
            await target_protocol.message_queue.put(message)
            
            self.logger.debug(
                f"Message {message.id} delivered to {message.to_agent}"
            )
            
            # Log successful delivery
            self.tech_logger.log_technical(
                'DEBUG',
                f"Message delivered successfully",
                {
                    'message_id': message.id,
                    'delivery_status': 'SUCCESS',
                    'queue_size': target_protocol.message_queue.qsize() if hasattr(target_protocol.message_queue, 'qsize') else 0
                }
            )
        else:
            self.logger.error(f"Target agent {message.to_agent} not found")
            self.stats["messages_failed"] += 1
            
            # Log error with details
            self.tech_logger.log_technical(
                'ERROR',
                f"Message routing failed - agent not found",
                {
                    'message_id': message.id,
                    'target_agent': message.to_agent,
                    'error': 'AGENT_NOT_FOUND',
                    'available_agents': list(self.agents.keys())
                }
            )
    
    def _summarize_params(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Summarize params for logging (avoid huge logs)"""
        summary = {}
        for key, value in params.items():
            if isinstance(value, str) and len(value) > 100:
                summary[key] = f"{value[:100]}... ({len(value)} chars)"
            elif isinstance(value, dict):
                summary[key] = f"<dict with {len(value)} keys>"
            elif isinstance(value, list):
                summary[key] = f"<list with {len(value)} items>"
            else:
                summary[key] = value
        return summary
    
    async def broadcast_message(
        self,
        message: A2AMessage,
        exclude_agents: Optional[List[str]] = None
    ):
        """Broadcast message to all registered agents"""
        exclude_agents = exclude_agents or []
        
        for agent_id in self.agents.keys():
            if agent_id not in exclude_agents:
                broadcast_msg = A2AMessage(
                    id=message.id,
                    method=message.method,
                    params=message.params,
                    from_agent=message.from_agent,
                    to_agent=agent_id,
                    message_type=message.message_type,
                    timestamp=message.timestamp,
                    correlation_id=message.correlation_id
                )
                await self.route_message(broadcast_msg)
    
    def get_agent_directory(self) -> Dict[str, Any]:
        """Get directory of all registered agents and their capabilities"""
        directory = {}
        for agent_id, protocol in self.agents.items():
            directory[agent_id] = protocol.get_agent_card()
        return directory
    
    def get_message_history(
        self,
        limit: Optional[int] = None
    ) -> List[Dict[str, Any]]:
        """Get message history for debugging/monitoring"""
        if limit:
            return self.message_history[-limit:]
        return self.message_history
    
    def get_stats(self) -> Dict[str, Any]:
        """Get broker statistics"""
        uptime = time.time() - self.start_time if self.start_time else 0
        
        return {
            "status": "running" if self.running else "stopped",
            "uptime_seconds": uptime,
            "agents_registered": len(self.agents),
            "messages_routed": self.stats["messages_routed"],
            "messages_failed": self.stats["messages_failed"],
            "message_history_size": len(self.message_history)
        }
    
    async def start(self):
        """Start the message broker"""
        self.running = True
        self.start_time = time.time()
        self.logger.info("Message Broker started")
        
        # Log start event
        self.comm_logger.info(json.dumps({
            "event": "broker_started",
            "timestamp": self.start_time
        }))
        
        # Main broker loop
        while self.running:
            try:
                await asyncio.sleep(0.1)
            except Exception as e:
                self.logger.error(f"Error in broker loop: {e}")
                await asyncio.sleep(1)
    
    async def stop(self):
        """Stop the message broker"""
        self.running = False
        
        # Log stop event
        self.comm_logger.info(json.dumps({
            "event": "broker_stopped",
            "timestamp": time.time(),
            "final_stats": self.get_stats()
        }))
        
        self.logger.info("Message Broker stopped")

