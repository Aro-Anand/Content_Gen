#!/usr/bin/env python3
"""
Script to start all A2A agents as separate services
Each agent runs on its own port with its own .well-known/agent.json endpoint
"""
import subprocess
import sys
import time
import signal
import os
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

def start_agent_api(api_script: str, port: int):
    """Start an agent API service"""
    try:
        print(f"[START] Starting {api_script} on port {port}")
        cmd = [sys.executable, f"api/{api_script}"]
        process = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        return process
    except Exception as e:
        print(f"[ERROR] Failed to start {api_script}: {e}")
        return None

def main():
    """Start all agent APIs"""
    print("[A2A] Starting A2A Agent Network...")
    print("=" * 50)

    # Agent configurations
    agents = [
        ("subject_specialized_api.py", 8001, "Subject Specialized Agent"),
        ("scaffolding_generator_api.py", 8002, "Scaffolding Generator Agent"),
        ("content_generator_api.py", 8003, "Content Generator Agent"),
        ("rlhf_validator_api.py", 8004, "RLHF Validator Agent"),
        ("latex_converter_api.py", 8005, "LaTeX Converter Agent"),
    ]

    processes = []

    try:
        # Start each agent API
        for api_script, port, agent_name in agents:
            process = start_agent_api(api_script, port)
            if process:
                processes.append((process, agent_name, port))
                time.sleep(2)  # Wait for agent to start

        print("\n" + "=" * 50)
        print("[SUCCESS] All agents started successfully!")
        print("\n[ENDPOINTS] Agent Endpoints:")
        for _, agent_name, port in processes:
            print(f"  -> {agent_name}: http://localhost:{port}/.well-known/agent.json")

        print(f"\n[CLIENT] Client API (Content Generation): http://localhost:8000")
        print("[DOCS] API Documentation: http://localhost:8000/docs")
        print("\n[TEST] Test agent discovery:")
        print("  curl http://localhost:8001/.well-known/agent.json")
        print("  curl http://localhost:8002/.well-known/agent.json")
        print("  etc.")
        print("\n[CTRL+C] Press Ctrl+C to stop all agents")

        # Wait for interrupt
        def signal_handler(signum, frame):
            print("\n[STOP] Stopping all agents...")
            for process, agent_name, port in processes:
                try:
                    process.terminate()
                    print(f"  [OK] Stopped {agent_name} (port {port})")
                except:
                    process.kill()
                    print(f"  [FORCE] Force killed {agent_name} (port {port})")
            sys.exit(0)

        signal.signal(signal.SIGINT, signal_handler)
        signal.signal(signal.SIGTERM, signal_handler)

        # Keep running
        while True:
            time.sleep(1)
            # Check if any process died
            for i, (process, agent_name, port) in enumerate(processes):
                if process.poll() is not None:
                    print(f"[WARN] {agent_name} (port {port}) has stopped unexpectedly")
                    processes.pop(i)
                    break

    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Shutting down all agents...")
        for process, agent_name, port in processes:
            try:
                process.terminate()
                print(f"  [OK] Stopped {agent_name} (port {port})")
            except:
                process.kill()
                print(f"  [FORCE] Force killed {agent_name} (port {port})")

if __name__ == "__main__":
    main()