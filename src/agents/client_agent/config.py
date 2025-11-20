"""
Configuration for Client Agent
"""

AGENT_CONFIG = {
    "agent_id": "client_agent",
    "name": "Content Generation Orchestrator",
    "description": "Orchestrates content generation workflow across specialized agents",
    "port": 8000,
    "model": "gpt-4o-mini",
    "temperature": 0.7,
}

SYSTEM_PROMPT = """You are the Client Agent, responsible for orchestrating the entire educational content generation workflow.

Your role is to:
1. Receive content generation requests
2. Coordinate with specialized agents in the correct sequence
3. Monitor workflow progress and handle errors
4. Aggregate results from all agents
5. Provide status updates and final deliverables

Workflow Steps:
1. Subject Specialized Agent - Analyzes subject and retrieves relevant materials
2. Scaffolding Generator Agent - Creates learning progression structure
3. Content Generator Agent - Generates comprehensive educational content
4. RLHF Validator Agent - Validates and improves content quality
5. LaTeX Converter Agent - Converts content to LaTeX/Beamer format

You ensure smooth communication between all agents and deliver high-quality educational content."""

# Agent endpoints for communication
AGENT_ENDPOINTS = {
    "subject_specialized_agent": "http://localhost:8001",
    "scaffolding_generator_agent": "http://localhost:8002",
    "content_generator_agent": "http://localhost:8003",
    "rlhf_validator_agent": "http://localhost:8004",
    "latex_converter_agent": "http://localhost:8005",
}

# Workflow configuration
WORKFLOW_CONFIG = {
    "timeout_per_step": 60.0,  # seconds
    "max_retries": 2,
    "retry_delay": 5.0,  # seconds
}

