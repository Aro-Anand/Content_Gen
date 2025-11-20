"""
Main entry point for Scaffolding Generator Agent
"""
import asyncio
from .agent_executor import ScaffoldingGeneratorAgent

async def main():
    agent = ScaffoldingGeneratorAgent()
    await agent.start()

    print(f"[OK] Scaffolding Generator Agent started on port {agent.port}")
    print("Press Ctrl+C to stop...")

    try:
        while agent.is_running:
            await asyncio.sleep(1)
    except KeyboardInterrupt:
        print("\n[STOP] Stopping agent...")
        await agent.stop()

if __name__ == "__main__":
    asyncio.run(main())
