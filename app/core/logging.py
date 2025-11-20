"""
Logging configuration and utilities
"""

import logging
import logging.handlers
from pathlib import Path
from typing import Optional
from .config import settings


def setup_logging(
    log_level: Optional[str] = None,
    log_file: Optional[str] = None
) -> logging.Logger:
    """Setup application logging"""
    
    level = getattr(logging, (log_level or settings.log_level).upper())
    
    # Create logger
    logger = logging.getLogger("content_generation")
    logger.setLevel(level)
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(level)
    console_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler
    if log_file:
        file_handler = logging.handlers.RotatingFileHandler(
            log_file,
            maxBytes=settings.log_file_max_bytes,
            backupCount=settings.log_file_backup_count
        )
        file_handler.setLevel(level)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        logger.addHandler(file_handler)
    
    return logger


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(f"content_generation.{name}")


def setup_agent_logging(agent_id: str) -> logging.Logger:
    """Setup logging for a specific agent"""
    log_file = settings.logs_dir / "agents" / f"{agent_id}.log"
    
    logger = logging.getLogger(f"agent.{agent_id}")
    logger.setLevel(getattr(logging, settings.log_level.upper()))
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # File handler for agent
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=settings.log_file_max_bytes,
        backupCount=settings.log_file_backup_count
    )
    file_formatter = logging.Formatter(
        '%(asctime)s | %(name)s | %(message)s | Technical: %(extra)s'
    )
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger


def setup_communication_logging() -> logging.Logger:
    """Setup logging for A2A communication"""
    log_file = settings.logs_dir / "communication" / "a2a_communication.log"
    
    logger = logging.getLogger("a2a_communication")
    logger.setLevel(logging.INFO)
    
    # Remove existing handlers
    for handler in logger.handlers[:]:
        logger.removeHandler(handler)
    
    # File handler for communication
    file_handler = logging.handlers.RotatingFileHandler(
        log_file,
        maxBytes=settings.log_file_max_bytes,
        backupCount=settings.log_file_backup_count
    )
    file_formatter = logging.Formatter('%(message)s')  # JSON only
    file_handler.setFormatter(file_formatter)
    logger.addHandler(file_handler)
    
    return logger
