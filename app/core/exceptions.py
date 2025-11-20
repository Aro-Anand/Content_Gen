"""
Custom exceptions for the Content Generation System
"""

from typing import Optional, Dict, Any


class ContentGenerationError(Exception):
    """Base exception for content generation errors"""
    
    def __init__(
        self, 
        message: str, 
        error_code: str = "GENERATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message)
        self.message = message
        self.error_code = error_code
        self.details = details or {}


class AgentCommunicationError(ContentGenerationError):
    """Exception for agent communication failures"""
    
    def __init__(
        self,
        message: str,
        agent_id: str,
        error_code: str = "AGENT_COMMUNICATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message, error_code, details)
        self.agent_id = agent_id


class WorkflowError(ContentGenerationError):
    """Exception for workflow execution errors"""
    
    def __init__(
        self,
        message: str,
        workflow_id: str,
        step: str,
        error_code: str = "WORKFLOW_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message, error_code, details)
        self.workflow_id = workflow_id
        self.step = step


class ValidationError(ContentGenerationError):
    """Exception for content validation errors"""
    
    def __init__(
        self,
        message: str,
        validation_type: str,
        error_code: str = "VALIDATION_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message, error_code, details)
        self.validation_type = validation_type


class LaTeXGenerationError(ContentGenerationError):
    """Exception for LaTeX generation errors"""
    
    def __init__(
        self,
        message: str,
        template_type: str,
        error_code: str = "LATEX_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message, error_code, details)
        self.template_type = template_type


class ConfigurationError(ContentGenerationError):
    """Exception for configuration errors"""
    
    def __init__(
        self,
        message: str,
        config_key: str,
        error_code: str = "CONFIG_ERROR",
        details: Optional[Dict[str, Any]] = None
    ):
        super().__init__(message, error_code, details)
        self.config_key = config_key
