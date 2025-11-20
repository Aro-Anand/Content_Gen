"""
Subject Specialized Agent API
"""
import uvicorn
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent))

from api.agent_base_api import BaseAgentAPI

# Import the subject specialized agent
from src.agents.subject_specialized_agent.agent_executor import SubjectSpecializedAgent

# Agent configuration
SUBJECT_AGENT_CONFIG = {
    "agent_id": "subject_specialized_agent",
    "name": "Subject Specialized Agent",
    "description": "Analyzes subjects and retrieves relevant educational materials",
    "port": 8001,
    "agent_type": "subject_analysis"
}

# Create API instance
subject_api = BaseAgentAPI(SubjectSpecializedAgent, SUBJECT_AGENT_CONFIG)

# Add subject-specific routes
@subject_api.app.post("/api/analyze")
async def analyze_subject(request: dict):
    """Analyze a subject and return relevant information"""
    if not subject_api.agent_instance:
        return {"error": "Agent not initialized"}

    try:
        result = await subject_api.agent_instance.process_task(request, {})
        return {"status": "success", "result": result}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    print(f"[START] Starting {SUBJECT_AGENT_CONFIG['name']} on port {SUBJECT_AGENT_CONFIG['port']}")
    uvicorn.run(subject_api.app, host="0.0.0.0", port=SUBJECT_AGENT_CONFIG["port"])
