"""
End-to-End System Test
Tests the complete workflow with all agents
"""
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.agents.rlhf_validator_agent.agent_executor import RLHFValidatorAgent


async def test_rlhf_validator():
    """Test RLHF Validator Agent"""
    print("\n" + "="*60)
    print("Testing RLHF Validator Agent")
    print("="*60)
    
    agent = RLHFValidatorAgent()
    await agent.start()
    
    # Test content
    test_content = """
    Quadratic Equations
    
    A quadratic equation is an equation of the form ax² + bx + c = 0, 
    where a, b, and c are constants and a ≠ 0.
    
    The solutions can be found using the quadratic formula:
    x = (-b ± √(b² - 4ac)) / (2a)
    
    Example: Solve x² - 5x + 6 = 0
    Here, a = 1, b = -5, c = 6
    
    Using the formula:
    x = (5 ± √(25 - 24)) / 2
    x = (5 ± 1) / 2
    
    Therefore, x = 3 or x = 2
    """
    
    task = {
        "generated_content": test_content,
        "subject": "Mathematics",
        "grade": "Grade 10",
        "topic": "Quadratic Equations",
        "chapter": "Algebra"
    }
    
    print("\n📝 Testing content validation...")
    result = await agent.process_task(task, {})
    
    print("\n✅ Validation Results:")
    print(f"   Overall Score: {result['overall_score']:.2f}/10")
    print(f"   Quality Level: {result['quality_level']}")
    print(f"   Was Enhanced: {result['was_enhanced']}")
    
    print("\n📊 Individual Scores:")
    for criterion, score in result['scores'].items():
        if criterion != 'overall':
            print(f"   {criterion.replace('_', ' ').title()}: {score}/10")
    
    if result['was_enhanced']:
        print("\n🔧 Content was enhanced due to low scores")
        print("\nEnhanced Content Preview:")
        print(result.get('enhanced_content', '')[:200] + "...")
    
    await agent.stop()
    
    return result['overall_score'] >= 6.0  # Pass if score >= 6.0


async def test_core_protocol():
    """Test core A2A protocol functionality"""
    print("\n" + "="*60)
    print("Testing A2A Protocol")
    print("="*60)
    
    from src.core.protocol import A2AMessage, MessageType, A2AProtocol
    from src.core.message_broker import MessageBroker
    import logging
    
    logger = logging.getLogger("test")
    
    # Create message broker
    broker = MessageBroker(logger)
    
    # Create two protocols
    protocol1 = A2AProtocol("agent1", logger)
    protocol2 = A2AProtocol("agent2", logger)
    
    # Register agents
    broker.register_agent("agent1", protocol1)
    broker.register_agent("agent2", protocol2)
    
    # Create test message
    message = A2AMessage(
        id="test_msg_1",
        method="test_method",
        params={"test": "data"},
        from_agent="agent1",
        to_agent="agent2",
        message_type=MessageType.REQUEST,
        timestamp=0.0
    )
    
    # Route message
    await broker.route_message(message)
    
    # Check message was delivered
    received = await protocol2.receive_message()
    
    if received and received.id == "test_msg_1":
        print("✅ Message routing successful")
        print(f"   Message ID: {received.id}")
        print(f"   Method: {received.method}")
        print(f"   From: {received.from_agent} → To: {received.to_agent}")
        return True
    else:
        print("❌ Message routing failed")
        return False


async def test_logging_system():
    """Test logging system"""
    print("\n" + "="*60)
    print("Testing Logging System")
    print("="*60)
    
    import logging
    from pathlib import Path
    
    # Check log directories
    log_dirs = [
        "logs/agents",
        "logs/communication",
        "logs/workflows",
        "logs/traces"
    ]
    
    all_exist = True
    for log_dir in log_dirs:
        path = Path(log_dir)
        if path.exists():
            print(f"✅ {log_dir} exists")
        else:
            print(f"❌ {log_dir} missing")
            all_exist = False
    
    # Test writing to log
    logger = logging.getLogger("test_logger")
    handler = logging.FileHandler("logs/agents/test_agent.log")
    handler.setFormatter(
        logging.Formatter('%(asctime)s - %(message)s')
    )
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)
    
    logger.info("Test log message")
    
    # Check if file was created
    if Path("logs/agents/test_agent.log").exists():
        print("✅ Log file writing successful")
        return all_exist
    else:
        print("❌ Log file writing failed")
        return False


def test_package_versions():
    """Test package versions"""
    print("\n" + "="*60)
    print("Testing Package Versions")
    print("="*60)
    
    packages = [
        ("langchain", "0.3.0"),
        ("langgraph", "0.2.0"),
        ("openai", "1.50.0"),
        ("streamlit", "1.40.0"),
        ("a2a_sdk", "0.3.0"),
    ]
    
    all_ok = True
    for module_name, min_version in packages:
        try:
            module = __import__(module_name)
            version = getattr(module, "__version__", "unknown")
            
            if version >= min_version or version == "unknown":
                print(f"✅ {module_name}: {version}")
            else:
                print(f"⚠️  {module_name}: {version} (update recommended)")
                all_ok = False
        except ImportError:
            print(f"❌ {module_name}: NOT INSTALLED")
            all_ok = False
    
    return all_ok


async def run_all_tests():
    """Run all tests"""
    print("\n" + "🧪 " + "="*56 + " 🧪")
    print("   Content Generation System v2.0 - System Tests")
    print("🧪 " + "="*56 + " 🧪")
    
    results = {}
    
    # Test 1: Package Versions
    results["packages"] = test_package_versions()
    
    # Test 2: Logging System
    results["logging"] = await test_logging_system()
    
    # Test 3: A2A Protocol
    results["protocol"] = await test_core_protocol()
    
    # Test 4: RLHF Validator
    try:
        results["rlhf_validator"] = await test_rlhf_validator()
    except Exception as e:
        print(f"\n❌ RLHF Validator test failed: {e}")
        results["rlhf_validator"] = False
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    total = len(results)
    passed = sum(1 for v in results.values() if v)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name.replace('_', ' ').title()}")
    
    print(f"\nTotal: {passed}/{total} tests passed")
    
    if passed == total:
        print("\n🎉 All tests passed! System is ready.")
        return True
    else:
        print(f"\n⚠️  {total - passed} test(s) failed. Please check and fix.")
        return False


def main():
    """Main test function"""
    success = asyncio.run(run_all_tests())
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

