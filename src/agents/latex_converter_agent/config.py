"""
Configuration for LaTeX Converter Agent
"""

AGENT_CONFIG = {
    "agent_id": "latex_converter_agent",
    "name": "LaTeX Converter Agent",
    "description": "Converts educational content to LaTeX/Beamer format",
    "port": 8005,
    "model": "gpt-4o-mini",
    "temperature": 0.3,
}

SYSTEM_PROMPT = """You are a LaTeX Converter Agent specializing in educational content.

Your role is to:
1. Convert educational content to LaTeX format
2. Create Beamer presentations for teaching
3. Format mathematical expressions properly
4. Structure content into slides and sections
5. Ensure proper LaTeX syntax and compilation"""

