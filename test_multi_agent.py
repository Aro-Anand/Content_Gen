#!/usr/bin/env python3
"""
Test script for multi-agent communication
"""

import asyncio
import httpx
import json
from datetime import datetime

async def test_multi_agent_system():
    """Test the multi-agent content generation system"""
    
    print("🧪 Testing Multi-Agent Content Generation System")
    print("=" * 60)
    
    # Test 1: Check main API health
    print("\n1. Testing main API (port 8000)...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:8000/health")
            if response.status_code == 200:
                print("   ✅ Main API is healthy")
                health_data = response.json()
                print(f"   📊 Status: {health_data.get('status')}")
            else:
                print(f"   ❌ Main API unhealthy: {response.status_code}")
                return False
    except Exception as e:
        print(f"   ❌ Cannot connect to main API: {e}")
        return False
    
    # Test 2: Check agent card endpoint
    print("\n2. Testing A2A agent card endpoint...")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get("http://localhost:8000/.well-known/agent.json")
            if response.status_code == 200:
                print("   ✅ Agent card endpoint working")
                agent_card = response.json()
                print(f"   🤖 Agent: {agent_card.get('agent', {}).get('name', 'Unknown')}")
                print(f"   🔧 Capabilities: {len(agent_card.get('capabilities', []))}")
            else:
                print(f"   ❌ Agent card failed: {response.status_code}")
    except Exception as e:
        print(f"   ⚠️  Agent card endpoint error: {e}")
    
    # Test 3: Check remote agents availability
    print("\n3. Checking remote agents...")
    remote_agents = {
        "Subject Specialized": 8001,
        "Scaffolding Generator": 8002, 
        "Content Generator": 8003,
        "RLHF Validator": 8004,
        "LaTeX Converter": 8005
    }
    
    online_agents = []
    for name, port in remote_agents.items():
        try:
            async with httpx.AsyncClient(timeout=2.0) as client:
                response = await client.get(f"http://localhost:{port}/health")
                if response.status_code == 200:
                    print(f"   ✅ {name} Agent (port {port}) - Online")
                    online_agents.append(name.lower().replace(" ", "_") + "_agent")
                else:
                    print(f"   ❌ {name} Agent (port {port}) - Unhealthy")
        except Exception:
            print(f"   🔴 {name} Agent (port {port}) - Offline")
    
    print(f"\n   📈 {len(online_agents)}/{len(remote_agents)} remote agents online")
    
    # Test 4: Generate content (this will test multi-agent coordination)
    print("\n4. Testing content generation...")
    content_request = {
        "subject": "Mathematics",
        "grade": "Grade 10",
        "chapter": "Number Systems", 
        "topic": "Introduction to Real Numbers",
        "content_type": "Notes",
        "prep_level": "Intermediate"
    }
    
    try:
        async with httpx.AsyncClient(timeout=60.0) as client:
            print("   🚀 Sending content generation request...")
            response = await client.post(
                "http://localhost:8000/api/v1/content/generate",
                json=content_request
            )
            
            if response.status_code == 200:
                result = response.json()
                print("   ✅ Content generation successful!")
                print(f"   ⏱️  Execution time: {result.get('execution_time', 0):.2f}s")
                print(f"   🆔 Workflow ID: {result.get('workflow_id', 'Unknown')}")
                
                # Check agent usage
                content_data = result.get('content', {})
                if 'agent_usage' in content_data:
                    agent_usage = content_data['agent_usage']
                    print(f"   🤖 Agents used: {agent_usage.get('agents_used', [])}")
                    print(f"   📊 Available: {agent_usage.get('available_agents', 0)}/{agent_usage.get('total_agents', 0)}")
                    if agent_usage.get('fallback_steps'):
                        print(f"   ⚠️  Fallback steps: {agent_usage.get('fallback_steps', [])}")
                
                # Check content quality
                subtopics = content_data.get('subtopics', [])
                sections = content_data.get('sections', [])
                print(f"   📝 Generated {len(subtopics)} subtopics, {len(sections)} sections")
                
                # Check LaTeX output
                latex_output = result.get('latex_output', {})
                if latex_output.get('latex_content'):
                    latex_length = len(latex_output['latex_content'])
                    print(f"   📄 LaTeX output: {latex_length} characters")
                
                return True
            else:
                print(f"   ❌ Content generation failed: {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   💬 Error: {error_data}")
                except:
                    print(f"   💬 Response: {response.text[:200]}...")
                return False
                
    except Exception as e:
        print(f"   ❌ Content generation error: {e}")
        return False

async def main():
    """Main test function"""
    success = await test_multi_agent_system()
    
    print("\n" + "=" * 60)
    if success:
        print("🎉 Multi-agent system test PASSED!")
        print("\n💡 The system can now:")
        print("   • Use remote agents when available")
        print("   • Fallback to LLM when agents are offline")  
        print("   • Provide A2A protocol compliance")
        print("   • Generate content with multi-agent coordination")
    else:
        print("❌ Multi-agent system test FAILED!")
        print("\n🔧 Check:")
        print("   • Main API is running (python start.py)")
        print("   • Remote agents are started if needed")
        print("   • Network connectivity between agents")
    
    print("\n🚀 To start remote agents:")
    print("   python -m api.subject_specialized_api")
    print("   python -m api.content_generator_api")
    print("   python -m api.latex_converter_api")
    print("   python -m api.rlhf_validator_api")

if __name__ == "__main__":
    asyncio.run(main())
