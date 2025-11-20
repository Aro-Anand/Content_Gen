"""
Content Generator Agent API
"""
import uvicorn
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from api.agent_base_api import BaseAgentAPI

# Import the content generator agent
from src.agents.content_generator_agent.agent_executor import ContentGeneratorAgent

# Agent configuration
CONTENT_AGENT_CONFIG = {
    "agent_id": "content_generator_agent",
    "name": "Content Generator Agent",
    "description": "Generates comprehensive educational content",
    "port": 8003,
    "agent_type": "content_generation"
}

# Create API instance
content_api = BaseAgentAPI(ContentGeneratorAgent, CONTENT_AGENT_CONFIG)

# Add content-specific routes
@content_api.app.post("/api/generate-content")
async def generate_content(request: dict):
    """Generate educational content"""
    if not content_api.agent_instance:
        return {"error": "Agent not initialized"}

    try:
        result = await content_api.agent_instance.process_task(request, {})
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    print(f"[START] Starting {CONTENT_AGENT_CONFIG['name']} on port {CONTENT_AGENT_CONFIG['port']}")
    uvicorn.run(content_api.app, host="0.0.0.0", port=CONTENT_AGENT_CONFIG["port"])
