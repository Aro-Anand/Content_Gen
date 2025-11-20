"""
Test A2A System Script
"""
import asyncio
import aiohttp
import json
import time
from typing import Dict, Any
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class A2ASystemTester:
    """Test the A2A system functionality"""
    
    def __init__(self):
        self.client_endpoint = "http://localhost:8000"
        self.agent_endpoints = {
            "client_agent": "http://localhost:8000",
            "subject_specialized_agent": "http://localhost:8001",
            "content_generator_agent": "http://localhost:8003"
        }
    
    async def test_agent_health(self, agent_name: str, endpoint: str) -> bool:
        """Test agent health"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{endpoint}/a2a/health", timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        health_data = await response.json()
                        logger.info(f"✅ {agent_name}: {health_data.get('status', 'unknown')}")
                        return True
                    else:
                        logger.error(f"❌ {agent_name}: HTTP {response.status}")
                        return False
        except Exception as e:
            logger.error(f"❌ {agent_name}: {e}")
            return False
    
    async def test_agent_capabilities(self, agent_name: str, endpoint: str) -> Dict[str, Any]:
        """Test agent capabilities"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(f"{endpoint}/a2a/capabilities", timeout=aiohttp.ClientTimeout(total=10)) as response:
                    if response.status == 200:
                        capabilities = await response.json()
                        logger.info(f"📋 {agent_name} capabilities: {list(capabilities.get('capabilities', {}).keys())}")
                        return capabilities
                    else:
                        logger.error(f"❌ {agent_name} capabilities: HTTP {response.status}")
                        return {}
        except Exception as e:
            logger.error(f"❌ {agent_name} capabilities: {e}")
            return {}
    
    async def test_agent_message(self, agent_name: str, endpoint: str, method: str, params: Dict[str, Any]) -> Dict[str, Any]:
        """Test sending message to agent"""
        try:
            message = {
                "method": method,
                "params": params,
                "id": f"test_{int(time.time() * 1000)}"
            }
            
            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{endpoint}/a2a/message", 
                    json=message,
                    timeout=aiohttp.ClientTimeout(total=60)
                ) as response:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"✅ {agent_name} message response received")
                        return result
                    else:
                        error_text = await response.text()
                        logger.error(f"❌ {agent_name} message: HTTP {response.status} - {error_text}")
                        return {"error": f"HTTP {response.status}"}
        except Exception as e:
            logger.error(f"❌ {agent_name} message: {e}")
            return {"error": str(e)}
    
    async def test_content_generation_workflow(self) -> Dict[str, Any]:
        """Test complete content generation workflow"""
        logger.info("🔄 Testing content generation workflow...")
        
        request = {
            "subject": "Mathematics",
            "grade": "Grade 10",
            "chapter": "Real Numbers", 
            "topic": "Rational and Irrational Numbers"
        }
        
        start_time = time.time()
        
        result = await self.test_agent_message(
            "client_agent",
            self.client_endpoint,
            "generate_content",
            request
        )
        
        execution_time = time.time() - start_time
        
        if "error" not in result:
            logger.info(f"✅ Workflow completed in {execution_time:.2f} seconds")
            logger.info(f"📊 Workflow ID: {result.get('result', {}).get('workflow_id', 'unknown')}")
            logger.info(f"📊 Status: {result.get('result', {}).get('status', 'unknown')}")
        else:
            logger.error(f"❌ Workflow failed: {result['error']}")
        
        return result
    
    async def test_agent_discovery(self) -> Dict[str, Any]:
        """Test agent discovery"""
        logger.info("🔍 Testing agent discovery...")
        
        result = await self.test_agent_message(
            "client_agent",
            self.client_endpoint,
            "discover_agents",
            {}
        )
        
        if "error" not in result:
            agents = result.get('result', {}).get('agents', {})
            logger.info(f"✅ Discovered {len(agents)} agents")
            for agent_id in agents.keys():
                logger.info(f"   📡 {agent_id}")
        else:
            logger.error(f"❌ Agent discovery failed: {result['error']}")
        
        return result
    
    async def run_comprehensive_test(self):
        """Run comprehensive system test"""
        print("=" * 80)
        print("🧪 A2A SYSTEM COMPREHENSIVE TEST")
        print("=" * 80)
        
        test_results = {
            "health_checks": {},
            "capabilities": {},
            "agent_discovery": {},
            "workflow_test": {},
            "overall_status": "unknown"
        }
        
        # Test 1: Health Checks
        logger.info("🏥 Testing agent health...")
        health_passed = 0
        for agent_name, endpoint in self.agent_endpoints.items():
            if await self.test_agent_health(agent_name, endpoint):
                test_results["health_checks"][agent_name] = "passed"
                health_passed += 1
            else:
                test_results["health_checks"][agent_name] = "failed"
        
        print(f"\n📊 Health Check Results: {health_passed}/{len(self.agent_endpoints)} agents healthy")
        
        # Test 2: Capabilities
        logger.info("\n📋 Testing agent capabilities...")
        for agent_name, endpoint in self.agent_endpoints.items():
            capabilities = await self.test_agent_capabilities(agent_name, endpoint)
            test_results["capabilities"][agent_name] = capabilities
        
        # Test 3: Agent Discovery
        logger.info("\n🔍 Testing agent discovery...")
        discovery_result = await self.test_agent_discovery()
        test_results["agent_discovery"] = discovery_result
        
        # Test 4: Content Generation Workflow
        logger.info("\n🔄 Testing content generation workflow...")
        workflow_result = await self.test_content_generation_workflow()
        test_results["workflow_test"] = workflow_result
        
        # Overall Assessment
        if health_passed == len(self.agent_endpoints) and "error" not in workflow_result:
            test_results["overall_status"] = "passed"
            overall_status = "✅ PASSED"
        else:
            test_results["overall_status"] = "failed"
            overall_status = "❌ FAILED"
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 TEST SUMMARY")
        print("=" * 80)
        print(f"🏥 Health Checks: {health_passed}/{len(self.agent_endpoints)} passed")
        print(f"🔍 Agent Discovery: {'✅ Passed' if 'error' not in discovery_result else '❌ Failed'}")
        print(f"🔄 Workflow Test: {'✅ Passed' if 'error' not in workflow_result else '❌ Failed'}")
        print(f"\n🎯 Overall Status: {overall_status}")
        
        if test_results["overall_status"] == "passed":
            print("\n🎉 A2A System is working correctly!")
            print("\n🔗 Next Steps:")
            print("   • Start Web UI: streamlit run ui/streamlit_app.py")
            print("   • Monitor Logs: tail -f logs/agents/*.log")
            print("   • View Communication: cat logs/communication/a2a_communication.log | jq '.'")
        else:
            print("\n⚠️  Some tests failed. Check the logs for details.")
            print("   • Agent Logs: logs/agents/")
            print("   • Communication Logs: logs/communication/")
        
        print("=" * 80)
        
        return test_results

async def main():
    """Main test function"""
    tester = A2ASystemTester()
    
    try:
        results = await tester.run_comprehensive_test()
        
        # Exit with appropriate code
        if results["overall_status"] == "passed":
            return 0
        else:
            return 1
            
    except Exception as e:
        logger.error(f"❌ Test execution failed: {e}")
        return 1

if __name__ == "__main__":
    exit_code = asyncio.run(main())
    exit(exit_code)
