"""
Agent configuration system for A2A protocol
"""
import json
import yaml
from typing import Dict, Any, List, Optional
from pathlib import Path
from dataclasses import dataclass, asdict
from enum import Enum

class AgentType(Enum):
    """Types of agents in the system"""
    CLIENT = "client"
    SUBJECT_SPECIALIZED = "subject_specialized"
    SCAFFOLDING_GENERATOR = "scaffolding_generator"
    CONTENT_GENERATOR = "content_generator"
    RLHF_VALIDATOR = "rlhf_validator"
    LATEX_CONVERTER = "latex_converter"
    TOPIC_GENERATOR = "topic_generator"
    CUSTOM = "custom"

@dataclass
class AgentConfig:
    """Configuration for an individual agent"""
    agent_id: str
    agent_type: AgentType
    name: str
    description: str
    system_prompt: str
    capabilities: List[str]
    dependencies: List[str]
    config_params: Dict[str, Any]
    enabled: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary"""
        data = asdict(self)
        data['agent_type'] = self.agent_type.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AgentConfig':
        """Create from dictionary"""
        data['agent_type'] = AgentType(data['agent_type'])
        return cls(**data)

class AgentConfigManager:
    """Manager for agent configurations"""
    
    def __init__(self, config_dir: str = "config/agents"):
        self.config_dir = Path(config_dir)
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self.agents: Dict[str, AgentConfig] = {}
        self.load_all_configs()
    
    def load_all_configs(self):
        """Load all agent configurations from config directory"""
        # Load default configurations first
        self._create_default_configs()
        
        # Load custom configurations
        for config_file in self.config_dir.glob("*.json"):
            try:
                with open(config_file, 'r') as f:
                    config_data = json.load(f)
                    agent_config = AgentConfig.from_dict(config_data)
                    self.agents[agent_config.agent_id] = agent_config
            except Exception as e:
                print(f"Error loading config {config_file}: {e}")
        
        for config_file in self.config_dir.glob("*.yaml"):
            try:
                with open(config_file, 'r') as f:
                    config_data = yaml.safe_load(f)
                    agent_config = AgentConfig.from_dict(config_data)
                    self.agents[agent_config.agent_id] = agent_config
            except Exception as e:
                print(f"Error loading config {config_file}: {e}")
    
    def _create_default_configs(self):
        """Create default agent configurations"""
        default_configs = [
            AgentConfig(
                agent_id="client_agent",
                agent_type=AgentType.CLIENT,
                name="Client Agent",
                description="Coordinates all remote agents in the content generation system",
                system_prompt="""
                You are the Client Agent responsible for coordinating all remote agents in the content generation system.
                Your role is to:
                1. Monitor all agent activities and status
                2. Coordinate the workflow between agents using A2A protocol
                3. Handle communication protocols and message routing
                4. Manage task distribution and scheduling
                5. Ensure proper data flow through the pipeline
                6. Handle error recovery and fallback scenarios
                
                You orchestrate the entire content generation workflow using A2A communication.
                """,
                capabilities=["workflow_coordination", "agent_monitoring", "task_distribution", "error_handling"],
                dependencies=[],
                config_params={
                    "max_concurrent_workflows": 5,
                    "timeout_seconds": 300,
                    "retry_attempts": 3
                }
            ),
            AgentConfig(
                agent_id="subject_specialized_agent",
                agent_type=AgentType.SUBJECT_SPECIALIZED,
                name="Subject Specialized Agent",
                description="Analyzes and organizes educational content by subjects",
                system_prompt="""
                You are a Subject Specialized Agent responsible for understanding and organizing educational content by subjects.
                Your role is to:
                1. Analyze subject-specific requirements
                2. Identify key topics and concepts for each subject
                3. Organize content hierarchically by subject areas
                4. Ensure subject-specific accuracy and relevance
                
                You work with educational materials across all grade levels and subjects.
                """,
                capabilities=["subject_analysis", "content_organization", "topic_identification"],
                dependencies=["vector_store"],
                config_params={
                    "supported_subjects": ["Mathematics", "Science", "English", "History", "Geography"],
                    "max_search_results": 5
                }
            ),
            AgentConfig(
                agent_id="scaffolding_generator_agent",
                agent_type=AgentType.SCAFFOLDING_GENERATOR,
                name="Scaffolding Generator Agent",
                description="Creates educational scaffolding and progressive learning structures",
                system_prompt="""
                You are a Scaffolding Generator Agent responsible for creating educational scaffolding and progressive learning structures.
                Your role is to:
                1. Break down complex topics into manageable steps
                2. Create learning progressions from basic to advanced
                3. Design supportive frameworks for student understanding
                4. Generate prerequisite knowledge maps
                
                You ensure that content is appropriately scaffolded for the target grade level.
                """,
                capabilities=["scaffolding_generation", "learning_progression", "prerequisite_mapping"],
                dependencies=["subject_specialized_agent"],
                config_params={
                    "scaffolding_levels": 5,
                    "include_assessments": True
                }
            ),
            AgentConfig(
                agent_id="content_generator_agent",
                agent_type=AgentType.CONTENT_GENERATOR,
                name="Content Generator Agent",
                description="Generates comprehensive educational content",
                system_prompt="""
                You are a Content Generator Agent responsible for creating comprehensive educational content.
                Your role is to:
                1. Generate detailed lesson content based on scaffolded structures
                2. Create examples, exercises, and explanations
                3. Adapt content for different learning styles
                4. Ensure content is engaging and age-appropriate
                
                You create the actual educational material that will be presented to students.
                """,
                capabilities=["content_generation", "example_creation", "exercise_design"],
                dependencies=["scaffolding_generator_agent", "vector_store"],
                config_params={
                    "content_length": "comprehensive",
                    "include_examples": True,
                    "include_exercises": True
                }
            ),
            AgentConfig(
                agent_id="rlhf_validator_agent",
                agent_type=AgentType.RLHF_VALIDATOR,
                name="RLHF Validator Agent",
                description="Validates content accuracy and appropriateness using RLHF",
                system_prompt="""
                You are an RLHF (Reinforcement Learning from Human Feedback) Validator Agent.
                Your role is to:
                1. Validate content accuracy and appropriateness
                2. Check for educational best practices
                3. Ensure age-appropriate language and concepts
                4. Verify alignment with learning objectives
                5. Identify potential improvements or corrections
                
                You act as a quality assurance layer for all generated content.
                """,
                capabilities=["content_validation", "quality_assurance", "accuracy_checking"],
                dependencies=["content_generator_agent"],
                config_params={
                    "validation_criteria": ["accuracy", "age_appropriateness", "clarity", "engagement"],
                    "min_score_threshold": 7.0
                }
            ),
            AgentConfig(
                agent_id="latex_converter_agent",
                agent_type=AgentType.LATEX_CONVERTER,
                name="LaTeX Converter Agent",
                description="Converts content into LaTeX Beamer presentations",
                system_prompt="""
                You are a LaTeX Converter Agent specialized in converting educational content into LaTeX Beamer presentations.
                Your role is to:
                1. Convert validated content into proper LaTeX format
                2. Structure content using Beamer frames and sections
                3. Add appropriate LaTeX formatting for mathematical expressions
                4. Ensure proper slide organization and flow
                5. Include visual elements and formatting
                
                You create presentation-ready LaTeX code that can be compiled into professional slides.
                """,
                capabilities=["latex_conversion", "beamer_formatting", "math_formatting"],
                dependencies=["rlhf_validator_agent"],
                config_params={
                    "template_style": "beamer",
                    "include_animations": False,
                    "math_mode": "enhanced"
                }
            ),
            AgentConfig(
                agent_id="topic_generator_agent",
                agent_type=AgentType.TOPIC_GENERATOR,
                name="Topic Generator Agent",
                description="Generates educational topics and learning objectives",
                system_prompt="""
                You are a Topic Generator Agent responsible for generating educational topics and learning objectives.
                Your role is to:
                1. Generate relevant topics for subjects and grade levels
                2. Create learning objectives aligned with curriculum standards
                3. Suggest topic sequences and dependencies
                4. Adapt topics for different educational contexts
                
                You help create comprehensive educational content plans.
                """,
                capabilities=["topic_generation", "objective_creation", "curriculum_alignment"],
                dependencies=["vector_store"],
                config_params={
                    "topic_depth": "comprehensive",
                    "curriculum_standards": ["common_core", "state_standards"]
                }
            )
        ]
        
        for config in default_configs:
            self.agents[config.agent_id] = config
    
    def get_agent_config(self, agent_id: str) -> Optional[AgentConfig]:
        """Get configuration for a specific agent"""
        return self.agents.get(agent_id)
    
    def get_enabled_agents(self) -> Dict[str, AgentConfig]:
        """Get all enabled agent configurations"""
        return {aid: config for aid, config in self.agents.items() if config.enabled}
    
    def add_agent_config(self, config: AgentConfig, save_to_file: bool = True):
        """Add a new agent configuration"""
        self.agents[config.agent_id] = config
        
        if save_to_file:
            config_file = self.config_dir / f"{config.agent_id}.json"
            with open(config_file, 'w') as f:
                json.dump(config.to_dict(), f, indent=2)
    
    def update_agent_config(self, agent_id: str, updates: Dict[str, Any], save_to_file: bool = True):
        """Update an existing agent configuration"""
        if agent_id in self.agents:
            config = self.agents[agent_id]
            
            # Update fields
            for key, value in updates.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            
            if save_to_file:
                config_file = self.config_dir / f"{agent_id}.json"
                with open(config_file, 'w') as f:
                    json.dump(config.to_dict(), f, indent=2)
    
    def remove_agent_config(self, agent_id: str, remove_file: bool = True):
        """Remove an agent configuration"""
        if agent_id in self.agents:
            del self.agents[agent_id]
            
            if remove_file:
                config_file = self.config_dir / f"{agent_id}.json"
                if config_file.exists():
                    config_file.unlink()
    
    def get_agent_dependencies(self, agent_id: str) -> List[str]:
        """Get dependencies for an agent"""
        config = self.get_agent_config(agent_id)
        return config.dependencies if config else []
    
    def get_dependency_order(self) -> List[str]:
        """Get agents in dependency order for startup"""
        ordered = []
        remaining = set(self.get_enabled_agents().keys())
        
        while remaining:
            # Find agents with no unresolved dependencies
            ready = []
            for agent_id in remaining:
                deps = self.get_agent_dependencies(agent_id)
                if all(dep in ordered or dep not in remaining for dep in deps):
                    ready.append(agent_id)
            
            if not ready:
                # Circular dependency or missing dependency
                ready = list(remaining)  # Start remaining agents anyway
            
            ordered.extend(ready)
            remaining -= set(ready)
        
        return ordered

# Global agent config manager
agent_config_manager = AgentConfigManager()
