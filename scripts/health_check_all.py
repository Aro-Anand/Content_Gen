"""
Health Check All Agents Script
"""
import asyncio
import aiohttp
import json
from typing import Dict, Any
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class A2AHealthChecker:
    """Health checker for all A2A agents"""
    
    def __init__(self):
        self.agents = {
            "Client Agent": "http://localhost:8000",
            "Subject Specialized Agent": "http://localhost:8001", 
            "Scaffolding Generator Agent": "http://localhost:8002",
            "Content Generator Agent": "http://localhost:8003",
            "RLHF Validator Agent": "http://localhost:8004",
            "LaTeX Converter Agent": "http://localhost:8005",
            "Topic Generator Agent": "http://localhost:8006"
        }
    
    async def check_agent_health(self, name: str, endpoint: str) -> Dict[str, Any]:
        """Check health of a single agent"""
        try:
            async with aiohttp.ClientSession() as session:
                # Health check
                async with session.get(f"{endpoint}/a2a/health", timeout=aiohttp.ClientTimeout(total=5)) as response:
                    if response.status == 200:
                        health_data = await response.json()
                        
                        # Get capabilities
                        async with session.get(f"{endpoint}/a2a/capabilities", timeout=aiohttp.ClientTimeout(total=5)) as cap_response:
                            if cap_response.status == 200:
                                cap_data = await cap_response.json()
                                capabilities = list(cap_data.get('capabilities', {}).keys())
                            else:
                                capabilities = []
                        
                        return {
                            "status": "healthy",
                            "health_data": health_data,
                            "capabilities": capabilities,
                            "endpoint": endpoint
                        }
                    else:
                        return {
                            "status": "unhealthy",
                            "error": f"HTTP {response.status}",
                            "endpoint": endpoint
                        }
                        
        except aiohttp.ClientConnectorError:
            return {
                "status": "unreachable",
                "error": "Connection refused (agent not running)",
                "endpoint": endpoint
            }
        except asyncio.TimeoutError:
            return {
                "status": "timeout",
                "error": "Health check timed out",
                "endpoint": endpoint
            }
        except Exception as e:
            return {
                "status": "error",
                "error": str(e),
                "endpoint": endpoint
            }
    
    async def check_all_agents(self) -> Dict[str, Dict[str, Any]]:
        """Check health of all agents"""
        print("=" * 80)
        print("🏥 A2A SYSTEM HEALTH CHECK")
        print("=" * 80)
        
        results = {}
        
        # Check all agents concurrently
        tasks = []
        for name, endpoint in self.agents.items():
            task = self.check_agent_health(name, endpoint)
            tasks.append((name, task))
        
        # Wait for all health checks to complete
        for name, task in tasks:
            result = await task
            results[name] = result
        
        # Display results
        healthy_count = 0
        
        for name, result in results.items():
            status = result["status"]
            
            if status == "healthy":
                print(f"✅ {name}")
                print(f"   📡 Endpoint: {result['endpoint']}")
                print(f"   💚 Status: {result['health_data'].get('status', 'unknown')}")
                print(f"   🆔 Agent ID: {result['health_data'].get('agent_id', 'unknown')}")
                print(f"   ⏱️  Uptime: {result['health_data'].get('uptime', 0):.1f}s")
                print(f"   🔧 Capabilities: {', '.join(result['capabilities'][:3])}{'...' if len(result['capabilities']) > 3 else ''}")
                healthy_count += 1
                
            elif status == "unreachable":
                print(f"🔴 {name}")
                print(f"   📡 Endpoint: {result['endpoint']}")
                print(f"   ❌ Status: Agent not running")
                
            elif status == "timeout":
                print(f"🟡 {name}")
                print(f"   📡 Endpoint: {result['endpoint']}")
                print(f"   ⏰ Status: Health check timed out")
                
            else:
                print(f"🔴 {name}")
                print(f"   📡 Endpoint: {result['endpoint']}")
                print(f"   ❌ Error: {result['error']}")
            
            print()
        
        # Summary
        print("=" * 80)
        print("📊 HEALTH CHECK SUMMARY")
        print("=" * 80)
        print(f"🏥 Total Agents: {len(self.agents)}")
        print(f"✅ Healthy: {healthy_count}")
        print(f"🔴 Unhealthy: {len(self.agents) - healthy_count}")
        print(f"📊 Health Rate: {(healthy_count / len(self.agents)) * 100:.1f}%")
        
        if healthy_count == len(self.agents):
            print("\n🎉 All agents are healthy!")
        elif healthy_count > 0:
            print(f"\n⚠️  {len(self.agents) - healthy_count} agents need attention")
            print("\n🔧 To start missing agents:")
            for name, result in results.items():
                if result["status"] != "healthy":
                    agent_module = name.lower().replace(" ", "_")
                    print(f"   python -m a2a_agents.{agent_module}")
        else:
            print("\n❌ No agents are running!")
            print("\n🚀 To start all agents:")
            print("   python scripts/start_all_agents.py")
        
        print("=" * 80)
        
        return results

async def main():
    """Main function"""
    checker = A2AHealthChecker()
    
    try:
        results = await checker.check_all_agents()
        
        # Return appropriate exit code
        healthy_count = sum(1 for r in results.values() if r["status"] == "healthy")
        if healthy_count == len(results):
            return 0  # All healthy
        elif healthy_count > 0:
            return 1  # Some unhealthy
        else:
            return 2  # All unhealthy
            
    except Exception as e:
        logger.error(f"❌ Health check failed: {e}")
        return 3

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
