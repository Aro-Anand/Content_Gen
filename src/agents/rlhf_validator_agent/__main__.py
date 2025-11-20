"""
RLHF Validator Agent - Main Entry Point
Run this agent as a standalone service
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from src.agents.rlhf_validator_agent.agent_executor import RLHFValidatorAgent


async def main():
    """Main entry point for RLHF Validator Agent"""
    print("="*60)
    print("RLHF Content Validator Agent")
    print("="*60)
    
    # Create and start agent
    agent = RLHFValidatorAgent()
    
    try:
        await agent.start()
        
        print(f"\n[OK] Agent ID: {agent.agent_id}")
        print(f"[OK] Agent Name: {agent.name}")
        print(f"[OK] Port: {agent.port}")
        print(f"[OK] Status: {agent.get_status()['status']}")
        print("\nAgent is running. Press Ctrl+C to stop...")
        print("="*60)
        
        # Keep running
        while agent.is_running:
            await asyncio.sleep(1)
            
    except KeyboardInterrupt:
        print("\n\nShutting down...")
    except Exception as e:
        print(f"\nError: {e}")
    finally:
        await agent.stop()
        print("Agent stopped.")


if __name__ == "__main__":
    asyncio.run(main())

