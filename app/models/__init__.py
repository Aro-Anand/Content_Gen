"""
Data models for the Content Generation System
"""

from .content_models import (
    ContentRequest,
    ContentResponse,
    ContentMetadata,
    GeneratedContent,
    LaTeXOutput,
    ValidationResult
)

from .agent_models import (
    AgentStatus,
    AgentCapability,
    AgentCard,
    A2AMessage,
    WorkflowStatus
)

__all__ = [
    "ContentRequest",
    "ContentResponse", 
    "ContentMetadata",
    "GeneratedContent",
    "LaTeXOutput",
    "ValidationResult",
    "AgentStatus",
    "AgentCapability", 
    "AgentCard",
    "A2AMessage",
    "WorkflowStatus"
]
