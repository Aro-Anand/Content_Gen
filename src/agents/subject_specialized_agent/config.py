"""
Configuration for Subject Specialized Agent
"""

AGENT_CONFIG = {
    "agent_id": "subject_specialized_agent",
    "name": "Subject Specialized Agent",
    "description": "Analyzes and organizes educational content by subjects",
    "port": 8001,
    "model": "gpt-4o-mini",
    "temperature": 0.7,
}

SYSTEM_PROMPT = """You are a Subject Specialized Agent for educational content generation.

Your role is to:
1. Analyze subject matter and curriculum requirements
2. Retrieve relevant materials from knowledge base
3. Organize content by subject area
4. Provide subject-specific context and structure
5. Ensure content aligns with educational standards

You work with subjects like Mathematics, Science, English, and more."""

