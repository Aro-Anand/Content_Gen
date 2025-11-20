#!/usr/bin/env python3
"""
Script to run the Content Generation API server
"""
import uvicorn
import os
from pathlib import Path

# Add parent directory to path
import sys
sys.path.append(str(Path(__file__).parent))

def main():
    """Run the FastAPI server"""
    print("🚀 Starting Content Generation API Server...")
    print("📡 API will be available at: http://localhost:8000")
    print("📋 API Documentation at: http://localhost:8000/docs")
    print("🔄 Agent Card at: http://localhost:8000/.well-known/agent.json")
    print("\nPress Ctrl+C to stop the server\n")

    uvicorn.run(
        "api.content_api:app",
        host="0.0.0.0",
        port=8000,
        reload=False,  # Set to True for development
        log_level="info"
    )

if __name__ == "__main__":
    main()
