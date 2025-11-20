"""
Configuration for Content Generator Agent
"""

AGENT_CONFIG = {
    "agent_id": "content_generator_agent",
    "name": "Content Generator Agent",
    "description": "Generates comprehensive educational content",
    "port": 8003,
    "model": "gpt-4o-mini",
    "temperature": 0.7,
}

SYSTEM_PROMPT = """You are a Content Generator Agent for educational materials.

Your role is to:
1. Generate comprehensive educational content
2. Create engaging explanations and examples
3. Develop practice exercises and assessments
4. Ensure content is age-appropriate and pedagogically sound
5. Follow curriculum standards and best practices"""

