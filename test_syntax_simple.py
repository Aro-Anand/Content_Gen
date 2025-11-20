#!/usr/bin/env python3
"""
Simple syntax test
"""

try:
    print("Testing import...")
    from src.agents.client_agent.agent_executor import ClientAgent
    print("✅ Import successful!")
    
    print("Testing instantiation...")
    agent = ClientAgent()
    print("✅ Agent creation successful!")
    
except SyntaxError as e:
    print(f"❌ Syntax Error: {e}")
    print(f"   File: {e.filename}")
    print(f"   Line: {e.lineno}")
    print(f"   Text: {e.text}")
except Exception as e:
    print(f"❌ Other Error: {e}")

print("Test completed.")
