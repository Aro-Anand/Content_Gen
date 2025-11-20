#!/usr/bin/env python3
"""
Content Generation System Installation Script
"""

import subprocess
import sys
import os
from pathlib import Path

def install_requirements():
    """Install all required packages"""
    requirements_file = Path(__file__).parent / "requirements.txt"
    
    if not requirements_file.exists():
        print("❌ requirements.txt not found")
        return False
    
    try:
        print("📦 Installing required packages...")
        subprocess.check_call([
            sys.executable, "-m", "pip", "install", "-r", str(requirements_file)
        ])
        print("✅ All packages installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install packages: {e}")
        return False

def setup_environment():
    """Setup environment configuration"""
    project_root = Path(__file__).parent
    config_example = project_root / "config.env.example"
    config_file = project_root / "config.env"
    
    if config_file.exists():
        print("✅ Environment file already exists")
        return True
    
    if config_example.exists():
        try:
            # Copy example to actual config
            with open(config_example, 'r') as src:
                content = src.read()
            
            with open(config_file, 'w') as dst:
                dst.write(content)
            
            print("✅ Environment file created from template")
            print("⚠️  Please edit config.env and add your OpenAI API key")
            return True
        except Exception as e:
            print(f"❌ Failed to create environment file: {e}")
            return False
    else:
        print("⚠️  No environment template found")
        return True

def main():
    """Main installation function"""
    print("🚀 Content Generation System Installation")
    print("=" * 50)
    
    # Install requirements
    if not install_requirements():
        print("❌ Installation failed")
        sys.exit(1)
    
    # Setup environment
    setup_environment()
    
    print("\n✅ Installation completed successfully!")
    print("\n📋 Next steps:")
    print("1. Edit config.env and add your OpenAI API key")
    print("2. Run: python start.py")
    print("3. Visit: http://localhost:8000/docs")

if __name__ == "__main__":
    main()
