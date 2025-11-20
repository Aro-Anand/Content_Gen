#!/usr/bin/env python3
"""
Content Generation System Startup Script
"""

import os
import sys
import asyncio
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def check_requirements():
    """Check if all requirements are met"""
    try:
        import fastapi
        import uvicorn
        import openai
        import langchain
        from pydantic_settings import BaseSettings
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing required package: {e}")
        if "pydantic_settings" in str(e):
            print("Run: pip install pydantic-settings==2.1.0")
        else:
            print("Run: pip install -r requirements.txt")
        return False

def check_environment():
    """Check environment configuration"""
    env_file = project_root / ".env"
    config_file = project_root / "config.env"
    
    if not env_file.exists() and not config_file.exists():
        print("⚠️  No environment file found")
        print("Copy config.env.example to config.env and add your OpenAI API key")
        return False
    
    # Load environment variables
    if env_file.exists():
        from dotenv import load_dotenv
        load_dotenv(env_file)
    elif config_file.exists():
        from dotenv import load_dotenv
        load_dotenv(config_file)
    
    openai_key = os.getenv("OPENAI_API_KEY")
    if not openai_key or openai_key == "your_openai_api_key_here":
        print("❌ OpenAI API key not configured")
        print("Set OPENAI_API_KEY in your environment file")
        return False
    
    print("✅ Environment configuration looks good")
    return True

def setup_directories():
    """Create necessary directories"""
    directories = [
        "logs",
        "logs/agents", 
        "logs/communication",
        "logs/errors",
        "output",
        "database/faiss_index"
    ]
    
    for dir_path in directories:
        full_path = project_root / dir_path
        full_path.mkdir(parents=True, exist_ok=True)
    
    print("✅ Directory structure created")

def check_port():
    """Check if port 8000 is available"""
    import socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    result = sock.connect_ex(('127.0.0.1', 8000))
    sock.close()
    
    if result == 0:
        print("❌ Port 8000 is already in use")
        print("   Another service is running on this port")
        print("   Please stop it or use a different port")
        return False
    
    return True

def main():
    """Main startup function"""
    print("🚀 Content Generation System Startup")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment
    if not check_environment():
        sys.exit(1)
    
    # Check port availability
    if not check_port():
        sys.exit(1)
    
    # Setup directories
    setup_directories()
    
    print("\n📋 System Information:")
    print(f"   Project Root: {project_root}")
    print(f"   Python Version: {sys.version}")
    print(f"   API Endpoint: http://localhost:{os.getenv('API_PORT', 8000)}")
    print(f"   Documentation: http://localhost:{os.getenv('API_PORT', 8000)}/docs")
    
    print("\n🎯 Starting Content Generation API...")
    print("   Press Ctrl+C to stop")
    print("=" * 50)
    
    # Start the application
    try:
        from main import app
        import uvicorn
        
        uvicorn.run(
            app,
            host=os.getenv("API_HOST", "0.0.0.0"),
            port=int(os.getenv("API_PORT", 8000)),
            reload=os.getenv("DEBUG", "false").lower() == "true",
            log_level=os.getenv("LOG_LEVEL", "info").lower()
        )
        
    except KeyboardInterrupt:
        print("\n\n⚠️  Shutting down...")
        print("✅ Content Generation System stopped")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
