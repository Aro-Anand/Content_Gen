"""
Unified System Logger for Content Generation System
Logs all operations to a single file for easy debugging
"""

import logging
import json
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional

class SystemLogger:
    """Unified logger for all system operations"""
    
    def __init__(self, log_file: str = "logs/system_operations.log"):
        self.log_file = Path(log_file)
        self.log_file.parent.mkdir(parents=True, exist_ok=True)
        
        # Setup logger
        self.logger = logging.getLogger("system_operations")
        self.logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers
        for handler in self.logger.handlers[:]:
            self.logger.removeHandler(handler)
        
        # File handler
        file_handler = logging.FileHandler(self.log_file, encoding='utf-8')
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)s | %(name)s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        file_handler.setFormatter(formatter)
        self.logger.addHandler(file_handler)
        
        # Console handler
        console_handler = logging.StreamHandler()
        console_handler.setFormatter(formatter)
        self.logger.addHandler(console_handler)
    
    def log_operation(
        self, 
        component: str, 
        operation: str, 
        level: str = "INFO",
        details: Optional[Dict[str, Any]] = None,
        error: Optional[Exception] = None
    ):
        """Log a system operation"""
        
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "component": component,
            "operation": operation,
            "details": details or {},
        }
        
        if error:
            log_entry["error"] = {
                "type": type(error).__name__,
                "message": str(error)
            }
        
        message = f"{component} | {operation}"
        if details:
            message += f" | {json.dumps(details, default=str)}"
        
        if error:
            message += f" | ERROR: {error}"
        
        if level.upper() == "DEBUG":
            self.logger.debug(message)
        elif level.upper() == "INFO":
            self.logger.info(message)
        elif level.upper() == "WARNING":
            self.logger.warning(message)
        elif level.upper() == "ERROR":
            self.logger.error(message)
        else:
            self.logger.info(message)
    
    def log_workflow_start(self, workflow_id: str, request_data: Dict[str, Any]):
        """Log workflow start"""
        self.log_operation(
            "WORKFLOW", 
            "START",
            details={
                "workflow_id": workflow_id,
                "subject": request_data.get("subject"),
                "grade": request_data.get("grade"),
                "topic": request_data.get("topic"),
                "content_type": request_data.get("content_type")
            }
        )
    
    def log_workflow_complete(self, workflow_id: str, execution_time: float, success: bool):
        """Log workflow completion"""
        self.log_operation(
            "WORKFLOW",
            "COMPLETE" if success else "FAILED",
            details={
                "workflow_id": workflow_id,
                "execution_time": execution_time,
                "success": success
            }
        )
    
    def log_agent_communication(self, from_agent: str, to_agent: str, task_type: str, success: bool, execution_time: float = None):
        """Log agent-to-agent communication"""
        self.log_operation(
            "A2A_COMMUNICATION",
            "TASK_COMPLETE" if success else "TASK_FAILED",
            details={
                "from_agent": from_agent,
                "to_agent": to_agent,
                "task_type": task_type,
                "success": success,
                "execution_time": execution_time
            }
        )
    
    def log_content_generation(self, subtopics_count: int, sections_count: int, latex_length: int):
        """Log content generation metrics"""
        self.log_operation(
            "CONTENT_GENERATION",
            "METRICS",
            details={
                "subtopics_generated": subtopics_count,
                "sections_generated": sections_count,
                "latex_characters": latex_length
            }
        )
    
    def log_api_request(self, endpoint: str, method: str, status_code: int, execution_time: float = None):
        """Log API requests"""
        self.log_operation(
            "API",
            "REQUEST",
            details={
                "endpoint": endpoint,
                "method": method,
                "status_code": status_code,
                "execution_time": execution_time
            }
        )

# Global system logger instance
system_logger = SystemLogger()
