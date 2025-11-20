"""
Base Agent class for A2A Protocol-based agents with LangGraph support
"""
import asyncio
import logging
import sys
from abc import ABC, abstractmethod
from typing import Dict, Any, List, Optional, Callable
from dataclasses import dataclass, field
import time

from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.graph import StateGraph, END

# Load environment variables
from dotenv import load_dotenv
import os
load_dotenv('config.env')  # Load from config.env if exists

try:
    from a2a import A2AAgent, AgentCapability
except ImportError:
    # Fallback if a2a-sdk is not installed yet
    print("Warning: a2a-sdk not found, using local implementation")
    from src.core.protocol import A2AAgent, AgentCapability


@dataclass
class AgentState:
    """Base state for agent processing"""
    messages: List[Dict[str, Any]] = field(default_factory=list)
    current_task: Optional[Dict[str, Any]] = None
    result: Optional[Dict[str, Any]] = None
    error: Optional[str] = None
    metadata: Dict[str, Any] = field(default_factory=dict)


class BaseA2AAgent(ABC):
    """
    Base class for all A2A Protocol agents with LangGraph integration
    
    This provides:
    - A2A protocol communication
    - LangGraph state management
    - OpenAI LLM integration
    - Logging and monitoring
    - Capability registration
    """
    
    def __init__(
        self,
        agent_id: str,
        name: str,
        description: str,
        system_prompt: str,
        port: int = 8000,
        model: str = "gpt-4o-mini",
        temperature: float = 0.7
    ):
        self.agent_id = agent_id
        self.name = name
        self.description = description
        self.system_prompt = system_prompt
        self.port = port
        
        # Setup logging
        self.logger = self._setup_logger()
        
        # Log agent initialization with technical details
        from src.core.logging_config import get_technical_logger
        tech_logger = get_technical_logger(self.agent_id)
        
        tech_logger.log_technical(
            'INFO',
            f"Agent initialization started",
            {
                'agent_id': agent_id,
                'agent_name': name,
                'port': port,
                'model': model,
                'temperature': temperature,
                'protocol': 'A2A v2.0',
                'framework': 'LangGraph',
                'python_version': sys.version.split()[0]
            }
        )
        
        # Log port binding
        tech_logger.log_port_binding(
            port=port,
            protocol='HTTP',
            status='allocated'
        )
        
        # Initialize LLM
        # Get API key from environment
        api_key = os.getenv('OPENAI_API_KEY')
        if not api_key:
            self.logger.warning(
                "OPENAI_API_KEY not set. Please set it in config.env or environment."
            )
        else:
            self.logger.info(f"OpenAI API key loaded successfully")
        
        self.llm = ChatOpenAI(
            model=model,
            temperature=temperature,
            api_key=api_key  # Explicitly pass the API key
        )
        
        tech_logger.log_technical(
            'INFO',
            f"LLM initialized",
            {
                'model': model,
                'temperature': temperature,
                'provider': 'OpenAI',
                'api_version': 'latest'
            }
        )
        
        # A2A Agent (will be initialized when a2a-sdk is available)
        self.a2a_agent = None
        self._initialize_a2a()
        
        # LangGraph workflow
        self.workflow: Optional[StateGraph] = None
        self._build_workflow()
        
        # Agent state
        self.is_running = False
        self.start_time: Optional[float] = None
        
        self.logger.info(f"Initialized {self.agent_id}")
    
    def _setup_logger(self) -> logging.Logger:
        """Setup agent-specific logger with technical details"""
        from src.core.logging_config import get_technical_logger
        
        # Use enhanced technical logger
        tech_logger = get_technical_logger(self.agent_id)
        
        # Log initialization with technical details
        tech_logger.log_technical(
            'INFO',
            f"Logger initialized for {self.agent_id}",
            {
                'agent_id': self.agent_id,
                'log_level': 'DEBUG',
                'log_file': f"logs/agents/{self.agent_id}.log",
                'encoding': 'UTF-8'
            }
        )
        
        return tech_logger.logger
    
    def _initialize_a2a(self):
        """Initialize A2A agent capabilities"""
        try:
            self.a2a_agent = A2AAgent(
                agent_id=self.agent_id,
                name=self.name,
                description=self.description,
                port=self.port
            )
            
            # Register default capabilities
            self._register_capabilities()
            
        except Exception as e:
            self.logger.warning(f"A2A initialization failed: {e}")
    
    def _register_capabilities(self):
        """Register agent capabilities - override in subclasses"""
        # Process task capability
        process_cap = AgentCapability(
            name="process_task",
            description=f"Process task with {self.name}",
            input_schema={
                "type": "object",
                "properties": {
                    "task": {"type": "object"}
                },
                "required": ["task"]
            },
            output_schema={
                "type": "object",
                "properties": {
                    "result": {"type": "object"},
                    "status": {"type": "string"}
                }
            }
        )
        
        if self.a2a_agent:
            self.a2a_agent.register_capability(process_cap, self._handle_task)
    
    def _build_workflow(self):
        """Build LangGraph workflow - override in subclasses"""
        workflow = StateGraph(AgentState)
        
        # Default workflow nodes
        workflow.add_node("process", self._process_node)
        
        # Set entry point
        workflow.set_entry_point("process")
        
        # End after processing
        workflow.add_edge("process", END)
        
        self.workflow = workflow.compile()
    
    async def _process_node(self, state: AgentState) -> AgentState:
        """Default processing node - override in subclasses"""
        try:
            if state.current_task:
                result = await self.process_task(
                    state.current_task,
                    state.metadata
                )
                state.result = result
        except Exception as e:
            state.error = str(e)
            self.logger.error(f"Error in process_node: {e}")
        
        return state
    
    async def _handle_task(self, params: Dict[str, Any]) -> Dict[str, Any]:
        """Handle incoming A2A task"""
        try:
            task = params.get("task", {})
            context = params.get("context", {})
            
            # Create initial state
            initial_state = AgentState(
                current_task=task,
                metadata=context
            )
            
            # Run workflow
            final_state = await self.workflow.ainvoke(initial_state)
            
            if final_state.error:
                return {
                    "status": "error",
                    "error": final_state.error
                }
            
            return {
                "status": "success",
                "result": final_state.result
            }
            
        except Exception as e:
            self.logger.error(f"Task handling error: {e}")
            return {
                "status": "error",
                "error": str(e)
            }
    
    @abstractmethod
    async def process_task(
        self,
        task: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process a task - must be implemented by subclasses"""
        pass
    
    async def llm_invoke(
        self,
        prompt: str,
        context: Optional[str] = None
    ) -> str:
        """Invoke LLM with prompt"""
        messages = [SystemMessage(content=self.system_prompt)]
        
        if context:
            messages.append(SystemMessage(content=f"Context: {context}"))
        
        messages.append(HumanMessage(content=prompt))
        
        try:
            response = await self.llm.ainvoke(messages)
            return response.content
        except Exception as e:
            self.logger.error(f"LLM invocation error: {e}")
            raise
    
    async def start(self):
        """Start the agent"""
        from src.core.logging_config import get_technical_logger
        tech_logger = get_technical_logger(self.agent_id)
        
        self.is_running = True
        self.start_time = time.time()
        
        # Log port binding activation
        tech_logger.log_port_binding(
            port=self.port,
            protocol='HTTP',
            status='BOUND'
        )
        
        # Log transport details
        tech_logger.log_transport_details(
            transport_type='HTTP/1.1',
            local_address=f'0.0.0.0:{self.port}',
            remote_address=None,
            status='LISTENING',
            metadata={
                'agent_id': self.agent_id,
                'agent_name': self.name,
                'capabilities': list(self.a2a_agent.capabilities.keys()) if self.a2a_agent else []
            }
        )
        
        if self.a2a_agent:
            await self.a2a_agent.start()
            
            # Log protocol initialization
            tech_logger.log_protocol_info(
                protocol_name='A2A',
                version='2.0',
                features=['JSON-RPC', 'capability_discovery', 'async_messaging'],
                endpoints={
                    'base_url': f'http://localhost:{self.port}',
                    'health': f'http://localhost:{self.port}/health',
                    'capabilities': f'http://localhost:{self.port}/capabilities'
                }
            )
        
        self.logger.info(f"{self.agent_id} started on port {self.port}")
        
        tech_logger.log_technical(
            'INFO',
            f"Agent fully operational",
            {
                'agent_id': self.agent_id,
                'port': self.port,
                'status': 'RUNNING',
                'transport': 'HTTP',
                'protocol': 'A2A v2.0',
                'start_time': self.start_time
            }
        )
    
    async def stop(self):
        """Stop the agent"""
        from src.core.logging_config import get_technical_logger
        tech_logger = get_technical_logger(self.agent_id)
        
        self.is_running = False
        uptime = time.time() - self.start_time if self.start_time else 0
        
        # Log port release
        tech_logger.log_port_binding(
            port=self.port,
            protocol='HTTP',
            status='RELEASED'
        )
        
        # Log shutdown details
        tech_logger.log_technical(
            'INFO',
            f"Agent shutting down",
            {
                'agent_id': self.agent_id,
                'port': self.port,
                'uptime_seconds': uptime,
                'status': 'STOPPED',
                'clean_shutdown': True
            }
        )
        
        if self.a2a_agent:
            await self.a2a_agent.stop()
        
        self.logger.info(
            f"{self.agent_id} stopped after {uptime:.2f} seconds"
        )
    
    def get_status(self) -> Dict[str, Any]:
        """Get agent status"""
        uptime = time.time() - self.start_time if self.start_time else 0
        
        return {
            "agent_id": self.agent_id,
            "name": self.name,
            "status": "running" if self.is_running else "stopped",
            "uptime": uptime,
            "port": self.port
        }

