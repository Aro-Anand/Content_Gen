"""
Content-related data models
"""

from datetime import datetime
from typing import Dict, List, Optional, Any
from pydantic import BaseModel, Field
from enum import Enum


class ContentType(str, Enum):
    """Content type enumeration"""
    NOTES = "Notes"
    MATERIAL = "Material"
    EXERCISE = "Exercise"
    EXAMPLES = "Examples"


class PreparationLevel(str, Enum):
    """Preparation level enumeration"""
    BASIC = "Basic"
    INTERMEDIATE = "Intermediate"
    ADVANCED = "Advanced"


class ContentRequest(BaseModel):
    """Request model for content generation"""
    subject: str = Field(..., description="Subject name (e.g., Mathematics)")
    grade: str = Field(..., description="Grade level (e.g., Grade 10)")
    chapter: str = Field(..., description="Chapter name")
    topic: str = Field(..., description="Specific topic")
    content_type: ContentType = Field(ContentType.NOTES, description="Type of content to generate")
    prep_level: PreparationLevel = Field(PreparationLevel.INTERMEDIATE, description="Preparation level")
    additional_requirements: Optional[str] = Field(None, description="Additional requirements or specifications")
    
    class Config:
        json_schema_extra = {
            "example": {
                "subject": "Mathematics",
                "grade": "Grade 10",
                "chapter": "Number Systems",
                "topic": "Introduction to Real Numbers",
                "content_type": "Notes",
                "prep_level": "Intermediate",
                "additional_requirements": "Include visual examples and practice problems"
            }
        }


class ContentMetadata(BaseModel):
    """Metadata for generated content"""
    workflow_id: str
    generation_timestamp: datetime
    subject: str
    grade: str
    chapter: str
    topic: str
    content_type: ContentType
    prep_level: PreparationLevel
    subtopics_count: int
    sections_count: int
    execution_time: float


class GeneratedSection(BaseModel):
    """Individual content section"""
    section_number: int
    subtopic: str
    content: str
    word_count: int


class LaTeXOutput(BaseModel):
    """LaTeX output model"""
    latex_content: str
    class_file_used: str
    compilation_ready: bool = True
    estimated_pages: Optional[int] = None


class ValidationResult(BaseModel):
    """Content validation result"""
    score: float = Field(..., ge=0, le=10, description="Quality score out of 10")
    feedback: str
    age_appropriate: bool
    content_accurate: bool
    clarity_rating: float = Field(..., ge=0, le=10)
    engagement_rating: float = Field(..., ge=0, le=10)
    improvement_suggestions: List[str] = Field(default_factory=list)


class GeneratedContent(BaseModel):
    """Complete generated content"""
    metadata: ContentMetadata
    subtopics: List[str]
    sections: List[GeneratedSection]
    main_content: str
    summary: Optional[str] = None


class ContentResponse(BaseModel):
    """Response model for content generation"""
    status: str = Field(..., description="Generation status")
    workflow_id: str
    execution_time: float
    
    # Content data
    content: GeneratedContent
    latex_output: LaTeXOutput
    validation: ValidationResult
    
    # Processing steps
    steps_completed: List[str]
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "completed",
                "workflow_id": "workflow_1732023456789",
                "execution_time": 12.5,
                "content": {
                    "metadata": {
                        "workflow_id": "workflow_1732023456789",
                        "generation_timestamp": "2024-11-19T14:30:56.789Z",
                        "subject": "Mathematics",
                        "grade": "Grade 10",
                        "chapter": "Number Systems",
                        "topic": "Introduction to Real Numbers",
                        "content_type": "Notes",
                        "prep_level": "Intermediate",
                        "subtopics_count": 5,
                        "sections_count": 5,
                        "execution_time": 12.5
                    },
                    "subtopics": ["Definition of Real Numbers", "Types of Real Numbers"],
                    "sections": [],
                    "main_content": "# Introduction to Real Numbers\n\n...",
                    "summary": "Real numbers include all rational and irrational numbers..."
                },
                "latex_output": {
                    "latex_content": "\\documentclass{notes}\n...",
                    "class_file_used": "notes.cls",
                    "compilation_ready": True,
                    "estimated_pages": 8
                },
                "validation": {
                    "score": 8.5,
                    "feedback": "Excellent content with clear explanations...",
                    "age_appropriate": True,
                    "content_accurate": True,
                    "clarity_rating": 9.0,
                    "engagement_rating": 8.0,
                    "improvement_suggestions": ["Add more visual examples"]
                },
                "steps_completed": [
                    "Generated subtopics",
                    "Created content sections",
                    "Generated LaTeX formatting",
                    "Performed content validation"
                ]
            }
        }


class ContentError(BaseModel):
    """Error response model"""
    status: str = "error"
    error_code: str
    error_message: str
    workflow_id: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.now)
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "error",
                "error_code": "GENERATION_FAILED",
                "error_message": "Failed to generate content due to invalid parameters",
                "workflow_id": "workflow_1732023456789",
                "timestamp": "2024-11-19T14:30:56.789Z"
            }
        }
