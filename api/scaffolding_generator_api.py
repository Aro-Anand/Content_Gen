"""
Scaffolding Generator Agent API
"""
import uvicorn
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from api.agent_base_api import BaseAgentAPI

# Import the scaffolding generator agent
from src.agents.scaffolding_generator_agent.agent_executor import ScaffoldingGeneratorAgent

# Agent configuration
SCAFFOLDING_AGENT_CONFIG = {
    "agent_id": "scaffolding_generator_agent",
    "name": "Scaffolding Generator Agent",
    "description": "Creates educational scaffolding and learning progression structures",
    "port": 8002,
    "agent_type": "scaffolding"
}

# Create API instance
scaffolding_api = BaseAgentAPI(ScaffoldingGeneratorAgent, SCAFFOLDING_AGENT_CONFIG)

# Add scaffolding-specific routes
@scaffolding_api.app.post("/api/generate-scaffolding")
async def generate_scaffolding(request: dict):
    """Generate scaffolding for educational content"""
    if not scaffolding_api.agent_instance:
        return {"error": "Agent not initialized"}

    try:
        result = await scaffolding_api.agent_instance.process_task(request, {})
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    print(f"[START] Starting {SCAFFOLDING_AGENT_CONFIG['name']} on port {SCAFFOLDING_AGENT_CONFIG['port']}")
    uvicorn.run(scaffolding_api.app, host="0.0.0.0", port=SCAFFOLDING_AGENT_CONFIG["port"])
