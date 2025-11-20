"""
Configuration settings for the Content Generation System
"""
import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv("config.env")

class Settings:
    """Application settings"""
    
    # API Keys
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    LANGCHAIN_API_KEY = os.getenv("LANGCHAIN_API_KEY")
    
    # Paths
    BASE_DIR = Path(__file__).parent.parent
    RESOURCES_DIR = BASE_DIR / "resources"
    PDFS_DIR = RESOURCES_DIR / "pdfs"
    DATABASE_DIR = BASE_DIR / "database"
    TEMPLATES_DIR = BASE_DIR / "templates"
    
    # FAISS Database
    FAISS_INDEX_PATH = DATABASE_DIR / "faiss_index"
    VECTOR_DIMENSION = int(os.getenv("VECTOR_DIMENSION", 1536))
    
    # Agent Configuration
    MAX_CONCURRENT_AGENTS = int(os.getenv("MAX_CONCURRENT_AGENTS", 5))
    AGENT_TIMEOUT = int(os.getenv("AGENT_TIMEOUT", 300))
    
    # UI Configuration
    STREAMLIT_SERVER_PORT = int(os.getenv("STREAMLIT_SERVER_PORT", 8501))
    STREAMLIT_SERVER_ADDRESS = os.getenv("STREAMLIT_SERVER_ADDRESS", "localhost")
    
    # Supported grades and subjects
    GRADES = [f"grade_{i}" for i in range(1, 13)]
    SUBJECTS = [
        "Mathematics", "Science", "English", "History", "Geography",
        "Physics", "Chemistry", "Biology", "Computer Science", "Economics"
    ]
    
    # Content types
    CONTENT_TYPES = ["Syllabus", "Material", "Notes", "Exercises", "Examples"]
    
    # LaTeX Template Configuration
    LATEX_TEMPLATE_PATH = TEMPLATES_DIR / "beamer_template.tex"
    
    @classmethod
    def create_directories(cls):
        """Create necessary directories if they don't exist"""
        directories = [
            cls.DATABASE_DIR,
            cls.TEMPLATES_DIR,
            cls.FAISS_INDEX_PATH.parent
        ]
        
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
    
    @classmethod
    def get_grade_path(cls, grade: str) -> Path:
        """Get the path for a specific grade's PDFs"""
        return cls.PDFS_DIR / grade
    
    @classmethod
    def validate_settings(cls) -> Dict[str, Any]:
        """Validate required settings"""
        issues = []
        
        if not cls.OPENAI_API_KEY:
            issues.append("OPENAI_API_KEY is not set")
        
        if not cls.PDFS_DIR.exists():
            issues.append(f"PDFs directory does not exist: {cls.PDFS_DIR}")
        
        return {
            "valid": len(issues) == 0,
            "issues": issues
        }

# Create singleton instance
settings = Settings()
