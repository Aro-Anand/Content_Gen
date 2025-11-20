"""
Start All Agents - New Modular Structure
Starts all agents in the correct order with proper dependencies
"""
import asyncio
import subprocess
import sys
import time
import os
from pathlib import Path

# Agent configurations
AGENTS = [
    {
        "name": "RLHF Validator Agent",
        "module": "src.agents.rlhf_validator_agent",
        "port": 8004,
        "wait": 3
    },
    {
        "name": "Subject Specialized Agent",
        "module": "src.agents.subject_specialized_agent",
        "port": 8001,
        "wait": 3
    },
    {
        "name": "Content Generator Agent",
        "module": "src.agents.content_generator_agent",
        "port": 8003,
        "wait": 3
    },
    {
        "name": "LaTeX Converter Agent",
        "module": "src.agents.latex_converter_agent",
        "port": 8005,
        "wait": 3
    },
    {
        "name": "Client Agent (Orchestrator)",
        "module": "src.agents.client_agent",
        "port": 8000,
        "wait": 5
    },
]

processes = []

def start_agent(agent):
    """Start an individual agent"""
    print(f"🚀 Starting {agent['name']} on port {agent['port']}...")
    
    try:
        # Ensure log directory exists
        os.makedirs("logs/agents", exist_ok=True)
        
        # Create log file for agent output
        log_file = f"logs/agents/{agent['module'].split('.')[-1]}_startup.log"
        
        # Open log file (will stay open for subprocess)
        log_handle = open(log_file, 'w')
        
        # Start agent as subprocess - let it run in background
        process = subprocess.Popen(
            [sys.executable, "-m", agent["module"]],
            stdout=log_handle,
            stderr=subprocess.STDOUT,
            text=True,
            creationflags=subprocess.CREATE_NEW_PROCESS_GROUP if sys.platform == 'win32' else 0
        )
        
        processes.append({
            "name": agent["name"],
            "process": process,
            "port": agent["port"],
            "log_handle": log_handle
        })
        
        # Wait for agent to initialize
        time.sleep(agent["wait"])
        
        # Check if still running
        if process.poll() is None:
            print(f"✅ {agent['name']} started successfully")
            print(f"   Log: {log_file}")
            return True
        else:
            print(f"❌ {agent['name']} failed to start")
            print(f"   Check log: {log_file}")
            return False
            
    except Exception as e:
        print(f"❌ Error starting {agent['name']}: {e}")
        return False

def stop_all_agents():
    """Stop all running agents"""
    print("\n🛑 Stopping all agents...")
    for proc_info in processes:
        try:
            proc_info["process"].terminate()
            proc_info["process"].wait(timeout=5)
            # Close log handle
            if "log_handle" in proc_info:
                proc_info["log_handle"].close()
            print(f"✅ Stopped {proc_info['name']}")
        except Exception as e:
            print(f"❌ Error stopping {proc_info['name']}: {e}")
            try:
                proc_info["process"].kill()
                if "log_handle" in proc_info:
                    proc_info["log_handle"].close()
            except:
                pass

def check_agents_health():
    """Check if all agents are still running"""
    all_running = True
    for proc_info in processes:
        if proc_info["process"].poll() is not None:
            print(f"⚠️  {proc_info['name']} has stopped unexpectedly")
            all_running = False
    return all_running

def main():
    """Main startup function"""
    print("="*60)
    print("Content Generation System - Agent Startup")
    print("Version 2.0 - Modular Architecture")
    print("="*60)
    print()
    
    # Start all agents
    success_count = 0
    for agent in AGENTS:
        if start_agent(agent):
            success_count += 1
        else:
            print(f"\n❌ Failed to start {agent['name']}")
            print("Stopping all agents...")
            stop_all_agents()
            return False
        print()
    
    print("="*60)
    print(f"✅ Successfully started {success_count}/{len(AGENTS)} agents")
    print("="*60)
    print()
    
    # Show agent endpoints
    print("📍 Agent Endpoints:")
    for proc_info in processes:
        print(f"   • {proc_info['name']}: http://localhost:{proc_info['port']}")
    print()
    
    print("💡 Tips:")
    print("   • View logs: tail -f logs/agents/<agent_id>.log")
    print("   • Communication logs: tail -f logs/communication/a2a_communication.log")
    print("   • UI: streamlit run ui/streamlit_app.py")
    print()
    print("Press Ctrl+C to stop all agents...")
    print("="*60)
    
    try:
        # Keep running and monitor
        while True:
            time.sleep(10)
            if not check_agents_health():
                print("\n⚠️  Some agents have stopped. Shutting down...")
                break
    except KeyboardInterrupt:
        print("\n\n⚠️  Interrupt received...")
    finally:
        stop_all_agents()
        print("\n✅ All agents stopped. Goodbye!")

if __name__ == "__main__":
    # Ensure we're in project root
    project_root = Path(__file__).parent.parent
    sys.path.insert(0, str(project_root))
    
    main()

