"""
Test script to demonstrate enhanced logging system
Run this to see all technical details being logged
"""
import asyncio
import sys
import time
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.core.logging_config import get_technical_logger, get_communication_logger


async def test_technical_logging():
    """Test technical logging features"""
    print("\n" + "="*70)
    print("[TEST] ENHANCED LOGGING SYSTEM")
    print("="*70 + "\n")
    
    # Create a technical logger
    tech_logger = get_technical_logger("test_demo_agent")
    print("[OK] Created technical logger\n")
    
    # 1. Test port binding logging
    print("[TEST] Test 1: Port Binding Logging")
    tech_logger.log_port_binding(
        port=9999,
        protocol='HTTP',
        status='ALLOCATED'
    )
    print("   -> Logged port allocation\n")
    
    await asyncio.sleep(0.5)
    
    tech_logger.log_port_binding(
        port=9999,
        protocol='HTTP',
        status='BOUND'
    )
    print("   -> Logged port binding\n")
    
    # 2. Test transport details logging
    print("[TEST] Test 2: Transport Details Logging")
    tech_logger.log_transport_details(
        transport_type='HTTP/1.1',
        local_address='0.0.0.0:9999',
        remote_address=None,
        status='LISTENING',
        metadata={
            'agent_id': 'test_demo_agent',
            'capabilities': ['test_capability_1', 'test_capability_2'],
            'queue_size': 0
        }
    )
    print("   -> Logged transport details\n")
    
    await asyncio.sleep(0.5)
    
    # 3. Test protocol info logging
    print("[TEST] Test 3: Protocol Information Logging")
    tech_logger.log_protocol_info(
        protocol_name='A2A',
        version='2.0',
        features=['JSON-RPC', 'capability_discovery', 'async_messaging'],
        endpoints={
            'base_url': 'http://localhost:9999',
            'health': 'http://localhost:9999/health',
            'capabilities': 'http://localhost:9999/capabilities'
        }
    )
    print("   -> Logged protocol information\n")
    
    await asyncio.sleep(0.5)
    
    # 4. Test agent communication logging
    print("[TEST] Test 4: Agent Communication Logging")
    tech_logger.log_agent_communication(
        event='message_sent',
        from_agent='test_demo_agent',
        to_agent='target_agent',
        method='test_method',
        message_format='JSON-RPC',
        transport='In-Memory Queue',
        details={
            'message_id': 'test_msg_123',
            'correlation_id': 'test_corr_456',
            'message_size_bytes': 512,
            'encoding': 'UTF-8'
        }
    )
    print("   -> Logged agent communication\n")
    
    await asyncio.sleep(0.5)
    
    # 5. Test communication logger (JSON)
    print("[TEST] Test 5: JSON Communication Logging")
    comm_logger = get_communication_logger()
    
    comm_logger.log_message(
        event_type='test_message_route',
        message_data={
            'id': 'msg_test_789',
            'from': 'test_demo_agent',
            'to': 'target_agent',
            'method': 'process_task',
            'type': 'request',
            'correlation_id': 'workflow_test_101'
        },
        transport_info={
            'protocol': 'A2A v2.0',
            'transport': 'In-Memory Queue',
            'format': 'JSON-RPC',
            'encoding': 'UTF-8',
            'size_bytes': 1024,
            'route': 'test_demo_agent -> target_agent'
        }
    )
    print("   -> Logged JSON message\n")
    
    await asyncio.sleep(0.5)
    
    # 6. Test agent registration
    print("[TEST] Test 6: Agent Registration Logging")
    comm_logger.log_agent_registration(
        agent_id='test_demo_agent',
        agent_info={
            'status': 'online',
            'capabilities': ['test_capability_1', 'test_capability_2'],
            'protocol_version': '2.0'
        },
        network_info={
            'transport': 'In-Memory Queue',
            'queue_type': 'asyncio.Queue',
            'port': 9999,
            'address': '0.0.0.0:9999'
        }
    )
    print("   -> Logged agent registration\n")
    
    # 7. Test shutdown logging
    print("[TEST] Test 7: Shutdown Logging")
    tech_logger.log_port_binding(
        port=9999,
        protocol='HTTP',
        status='RELEASED'
    )
    print("   -> Logged port release\n")
    
    tech_logger.log_technical(
        'INFO',
        'Agent shutting down gracefully',
        {
            'agent_id': 'test_demo_agent',
            'uptime_seconds': 5.0,
            'clean_shutdown': True,
            'reason': 'test_complete'
        }
    )
    print("   -> Logged shutdown\n")
    
    # Summary
    print("="*70)
    print("[SUCCESS] ALL TESTS COMPLETE!")
    print("="*70)
    print("\n[FILES] Check the log files:\n")
    print("   Agent Log:         logs/agents/test_demo_agent.log")
    print("   Communication Log: logs/communication/a2a_communication.log")
    print("\n[VIEW] View logs with:\n")
    print("   Get-Content logs\\agents\\test_demo_agent.log")
    print("   Get-Content logs\\communication\\a2a_communication.log")
    print("\n[FILTER] Filter technical details:\n")
    print("   Get-Content logs\\agents\\test_demo_agent.log | Select-String 'Technical:'")
    print()


if __name__ == "__main__":
    print("\n[START] Enhanced Logging System Test\n")
    asyncio.run(test_technical_logging())

