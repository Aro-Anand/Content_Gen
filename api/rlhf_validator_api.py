"""
RLHF Validator Agent API
"""
import uvicorn
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from api.agent_base_api import BaseAgentAPI

# Import the RLHF validator agent
from src.agents.rlhf_validator_agent.agent_executor import RLHFValidatorAgent

# Agent configuration
RLHF_AGENT_CONFIG = {
    "agent_id": "rlhf_validator_agent",
    "name": "RLHF Validator Agent",
    "description": "Validates and improves content quality using reinforcement learning",
    "port": 8004,
    "agent_type": "validation"
}

# Create API instance
rlhf_api = BaseAgentAPI(RLHFValidatorAgent, RLHF_AGENT_CONFIG)

# Add RLHF-specific routes
@rlhf_api.app.post("/api/validate-content")
async def validate_content(request: dict):
    """Validate educational content quality"""
    if not rlhf_api.agent_instance:
        return {"error": "Agent not initialized"}

    try:
        result = await rlhf_api.agent_instance.process_task(request, {})
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    print(f"[START] Starting {RLHF_AGENT_CONFIG['name']} on port {RLHF_AGENT_CONFIG['port']}")
    uvicorn.run(rlhf_api.app, host="0.0.0.0", port=RLHF_AGENT_CONFIG["port"])
