#!/usr/bin/env python3
"""
Check if port 8000 is available before starting the API
"""

import socket
import sys
import subprocess
import os

def check_port(port):
    """Check if a port is available"""
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', port))
    sock.close()
    return result != 0

def find_processes_using_port(port):
    """Find processes using a specific port"""
    try:
        if os.name == 'nt':  # Windows
            result = subprocess.run(
                ['netstat', '-ano'],
                capture_output=True,
                text=True
            )
            processes = []
            for line in result.stdout.split('\n'):
                if f':{port}' in line and 'LISTENING' in line:
                    parts = line.split()
                    if len(parts) > 4:
                        pid = parts[-1]
                        processes.append(pid)
            return processes
        else:  # Unix/Linux
            result = subprocess.run(
                ['lsof', '-i', f':{port}'],
                capture_output=True,
                text=True
            )
            processes = []
            for line in result.stdout.split('\n')[1:]:
                if line.strip():
                    parts = line.split()
                    if len(parts) > 1:
                        processes.append(parts[1])
            return processes
    except Exception as e:
        return []

def main():
    port = 8000
    
    print(f"🔍 Checking port {port}...")
    
    if check_port(port):
        print(f"✅ Port {port} is available")
        return 0
    else:
        print(f"❌ Port {port} is in use")
        
        processes = find_processes_using_port(port)
        if processes:
            print(f"\n⚠️  Processes using port {port}:")
            for pid in set(processes):
                try:
                    if os.name == 'nt':  # Windows
                        result = subprocess.run(
                            ['tasklist', '/FI', f'PID eq {pid}'],
                            capture_output=True,
                            text=True
                        )
                        print(f"   PID {pid}: {result.stdout.split('\\n')[3] if len(result.stdout.split('\\n')) > 3 else 'Unknown'}")
                    else:
                        result = subprocess.run(
                            ['ps', '-p', pid, '-o', 'comm='],
                            capture_output=True,
                            text=True
                        )
                        print(f"   PID {pid}: {result.stdout.strip()}")
                except:
                    print(f"   PID {pid}: Unknown process")
            
            print(f"\n💡 To free the port, run:")
            if os.name == 'nt':  # Windows
                for pid in set(processes):
                    print(f"   taskkill /F /PID {pid}")
            else:
                for pid in set(processes):
                    print(f"   kill -9 {pid}")
        
        return 1

if __name__ == "__main__":
    sys.exit(main())
