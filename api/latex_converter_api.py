"""
LaTeX Converter Agent API
"""
import uvicorn
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from api.agent_base_api import BaseAgentAPI

# Import the LaTeX converter agent
from src.agents.latex_converter_agent.agent_executor import LaTeXConverterAgent

# Agent configuration
LATEX_AGENT_CONFIG = {
    "agent_id": "latex_converter_agent",
    "name": "LaTeX Converter Agent",
    "description": "Converts educational content to LaTeX and Beamer formats",
    "port": 8005,
    "agent_type": "latex_conversion"
}

# Create API instance
latex_api = BaseAgentAPI(LaTeXConverterAgent, LATEX_AGENT_CONFIG)

# Add LaTeX-specific routes
@latex_api.app.post("/api/convert-latex")
async def convert_to_latex(request: dict):
    """Convert content to LaTeX format"""
    if not latex_api.agent_instance:
        return {"error": "Agent not initialized"}

    try:
        result = await latex_api.agent_instance.process_task(request, {})
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    print(f"[START] Starting {LATEX_AGENT_CONFIG['name']} on port {LATEX_AGENT_CONFIG['port']}")
    uvicorn.run(latex_api.app, host="0.0.0.0", port=LATEX_AGENT_CONFIG["port"])
