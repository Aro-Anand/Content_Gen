"""
Subject Specialized Agent - Main Entry Point
"""
import asyncio
import sys
from pathlib import Path

project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agents.subject_specialized_agent.agent_executor import SubjectSpecializedAgent


async def main():
    print("="*60)
    print("Subject Specialized Agent")
    print("="*60)
    
    agent = SubjectSpecializedAgent()
    
    try:
        await agent.start()
        print(f"\n[OK] Agent started on port {agent.port}")
        print("Agent is running. Press Ctrl+C to stop...")
        print("="*60)
        
        while agent.is_running:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    finally:
        await agent.stop()
        print("Agent stopped.")


if __name__ == "__main__":
    asyncio.run(main())

