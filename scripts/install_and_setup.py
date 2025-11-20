"""
Installation and Setup Script for Content Generation System v2.0
"""
import subprocess
import sys
import os
from pathlib import Path

def run_command(command, description):
    """Run a shell command"""
    print(f"\n{'='*60}")
    print(f"▶️  {description}")
    print(f"{'='*60}")
    
    try:
        result = subprocess.run(
            command,
            shell=True,
            check=True,
            capture_output=True,
            text=True
        )
        print(result.stdout)
        print(f"✅ {description} - SUCCESS")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} - FAILED")
        print(f"Error: {e.stderr}")
        return False

def create_directories():
    """Create necessary directories"""
    print(f"\n{'='*60}")
    print("📁 Creating directory structure...")
    print(f"{'='*60}")
    
    directories = [
        "logs/agents",
        "logs/communication",
        "logs/workflows",
        "logs/traces",
        "logs/errors",
        "output",
        "resources/pdfs",
        "database/faiss_index",
        "config/agents",
    ]
    
    for dir_path in directories:
        Path(dir_path).mkdir(parents=True, exist_ok=True)
        print(f"✅ Created: {dir_path}")
    
    print("\n✅ All directories created successfully")

def verify_python_version():
    """Verify Python version"""
    print(f"\n{'='*60}")
    print("🐍 Verifying Python version...")
    print(f"{'='*60}")
    
    version = sys.version_info
    print(f"Python version: {version.major}.{version.minor}.{version.micro}")
    
    if version.major >= 3 and version.minor >= 9:
        print("✅ Python version is compatible (>= 3.9)")
        return True
    else:
        print("❌ Python 3.9 or higher is required")
        return False

def install_dependencies():
    """Install Python dependencies"""
    commands = [
        (
            f"{sys.executable} -m pip install --upgrade pip",
            "Upgrading pip"
        ),
        (
            f"{sys.executable} -m pip install -r requirements.txt",
            "Installing dependencies from requirements.txt"
        ),
    ]
    
    for command, description in commands:
        if not run_command(command, description):
            return False
    
    return True

def verify_installation():
    """Verify key packages are installed"""
    print(f"\n{'='*60}")
    print("🔍 Verifying installation...")
    print(f"{'='*60}")
    
    packages = [
        ("langchain", "LangChain"),
        ("langgraph", "LangGraph"),
        ("openai", "OpenAI SDK"),
        ("streamlit", "Streamlit"),
        ("a2a_sdk", "A2A SDK"),
        ("faiss", "FAISS"),
    ]
    
    all_installed = True
    for module_name, display_name in packages:
        try:
            __import__(module_name)
            print(f"✅ {display_name} installed")
        except ImportError:
            print(f"❌ {display_name} NOT installed")
            all_installed = False
    
    return all_installed

def setup_environment():
    """Setup environment file"""
    print(f"\n{'='*60}")
    print("⚙️  Setting up environment...")
    print(f"{'='*60}")
    
    env_file = Path("config.env")
    
    if env_file.exists():
        print("✅ config.env already exists")
        return True
    
    # Create from template
    template = """# Content Generation System Configuration

# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Agent Ports
CLIENT_AGENT_PORT=8000
SUBJECT_AGENT_PORT=8001
SCAFFOLDING_AGENT_PORT=8002
CONTENT_AGENT_PORT=8003
RLHF_AGENT_PORT=8004
LATEX_AGENT_PORT=8005

# Database Configuration
VECTOR_STORE_PATH=database/faiss_index

# Logging Configuration
LOG_LEVEL=INFO
LOG_FORMAT=json

# UI Configuration
STREAMLIT_PORT=8501
"""
    
    try:
        env_file.write_text(template)
        print("✅ Created config.env template")
        print("⚠️  IMPORTANT: Edit config.env and add your OpenAI API key!")
        return True
    except Exception as e:
        print(f"❌ Failed to create config.env: {e}")
        return False

def display_next_steps():
    """Display next steps"""
    print(f"\n{'='*60}")
    print("🎉 Installation Complete!")
    print(f"{'='*60}")
    print()
    print("📝 Next Steps:")
    print()
    print("1. Configure your API key:")
    print("   • Edit config.env")
    print("   • Add your OpenAI API key")
    print()
    print("2. Test individual agents:")
    print("   python -m src.agents.rlhf_validator_agent")
    print()
    print("3. Start all agents:")
    print("   python scripts/start_all_agents_v2.py")
    print()
    print("4. Launch UI:")
    print("   streamlit run ui/streamlit_app.py")
    print()
    print("5. View documentation:")
    print("   • REFACTORING_SUMMARY.md - Complete system overview")
    print("   • MIGRATION_GUIDE.md - Migration instructions")
    print("   • QUICK_START.md - Quick start guide")
    print()
    print("📚 For more information:")
    print("   • A2A Protocol: https://a2aprotocol.net/")
    print("   • LangGraph: https://python.langchain.com/docs/langgraph")
    print()
    print(f"{'='*60}")

def main():
    """Main installation function"""
    print("\n")
    print("🚀 " + "="*56 + " 🚀")
    print("   Content Generation System v2.0 - Installation & Setup")
    print("🚀 " + "="*56 + " 🚀")
    
    # Verify Python version
    if not verify_python_version():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Installation failed!")
        sys.exit(1)
    
    # Verify installation
    if not verify_installation():
        print("\n⚠️  Some packages failed to install. Please check and retry.")
        sys.exit(1)
    
    # Setup environment
    setup_environment()
    
    # Display next steps
    display_next_steps()

if __name__ == "__main__":
    main()

