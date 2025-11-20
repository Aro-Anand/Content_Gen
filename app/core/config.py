"""
Application configuration
"""

import os
from pathlib import Path
from typing import List, Optional
from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # Basic app info
    app_name: str = "Content Generation API"
    app_version: str = "2.0.0"
    debug: bool = False
    
    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_prefix: str = "/api/v1"
    
    # CORS settings
    cors_origins: List[str] = ["*"]
    cors_allow_credentials: bool = True
    cors_allow_methods: List[str] = ["*"]
    cors_allow_headers: List[str] = ["*"]
    
    # Database settings
    database_url: Optional[str] = None
    vector_store_path: str = "database/faiss_index"
    
    # AI/LLM settings
    openai_api_key: Optional[str] = Field(None, env="OPENAI_API_KEY")
    default_model: str = "gpt-4o-mini"
    default_temperature: float = 0.7
    
    # Agent settings
    agent_timeout: int = 30
    max_retries: int = 3
    
    # Content generation settings
    max_subtopics: int = 8
    max_sections: int = 5
    default_content_type: str = "Notes"
    default_prep_level: str = "Intermediate"
    
    # File paths
    base_dir: Path = Path(__file__).parent.parent.parent
    output_dir: Path = base_dir / "output"
    templates_dir: Path = base_dir / "templates"
    latex_templates_dir: Path = templates_dir / "latex"
    logs_dir: Path = base_dir / "logs"
    
    # Logging settings
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file_max_bytes: int = 10 * 1024 * 1024  # 10MB
    log_file_backup_count: int = 5
    
    # A2A Protocol settings
    a2a_protocol_version: str = "2.0"
    message_timeout: int = 30
    max_message_size: int = 1024 * 1024  # 1MB
    
    # Agent endpoints
    client_agent_port: int = 8000
    subject_agent_port: int = 8001
    scaffolding_agent_port: int = 8002
    content_generator_port: int = 8003
    rlhf_validator_port: int = 8004
    latex_converter_port: int = 8005
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        # Ensure directories exist
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.logs_dir / "agents").mkdir(parents=True, exist_ok=True)
        (self.logs_dir / "communication").mkdir(parents=True, exist_ok=True)
        (self.logs_dir / "errors").mkdir(parents=True, exist_ok=True)
    
    @property
    def agent_endpoints(self) -> dict:
        """Get all agent endpoints"""
        return {
            "client_agent": f"http://localhost:{self.client_agent_port}",
            "subject_specialized_agent": f"http://localhost:{self.subject_agent_port}",
            "scaffolding_generator_agent": f"http://localhost:{self.scaffolding_agent_port}",
            "content_generator_agent": f"http://localhost:{self.content_generator_port}",
            "rlhf_validator_agent": f"http://localhost:{self.rlhf_validator_port}",
            "latex_converter_agent": f"http://localhost:{self.latex_converter_port}"
        }


# Global settings instance
settings = Settings()
