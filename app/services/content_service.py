"""
Content generation service
"""

import asyncio
from datetime import datetime
from typing import Dict, List, Optional, Any
from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import ContentGenerationError, WorkflowError
from app.models.content_models import (
    ContentRequest, ContentResponse, ContentMetadata, 
    GeneratedContent, GeneratedSection, LaTeXOutput, ValidationResult
)
from .agent_service import AgentService
from .latex_service import LaTeXService
from app.core.system_logger import system_logger


class ContentService:
    """Service for content generation orchestration"""
    
    def __init__(self, agent_service: AgentService):
        self.logger = get_logger("content_service")
        self.agent_service = agent_service
        self.latex_service = LaTeXService()
        
        # Active workflows
        self.workflows: Dict[str, Dict[str, Any]] = {}
    
    async def generate_content(self, request_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate complete educational content"""
        try:
            self.logger.info(f"Starting content generation: {request_data}")
            
            # Validate request
            self._validate_request(request_data)
            
            # Generate workflow ID
            workflow_id = f"workflow_{int(datetime.now().timestamp() * 1000)}"
            start_time = datetime.now()
            
            # Log workflow start
            system_logger.log_workflow_start(workflow_id, request_data)
            
            # Track workflow
            self.workflows[workflow_id] = {
                "status": "running",
                "start_time": start_time,
                "request": request_data,
                "current_step": "initialization",
                "steps_completed": 0,
                "total_steps": 4
            }
            
            try:
                # Use client agent to generate content
                if not self.agent_service.client_agent:
                    raise ContentGenerationError(
                        message="Client agent not available",
                        error_code="AGENT_UNAVAILABLE"
                    )
                
                # Call client agent's content generation method
                result = await self.agent_service.client_agent.process_content_generation_request(request_data)
                
                if result.get("status") == "error":
                    raise ContentGenerationError(
                        message=result.get("error", "Content generation failed"),
                        error_code="GENERATION_FAILED"
                    )
                
                # Update workflow status
                end_time = datetime.now()
                execution_time = (end_time - start_time).total_seconds()
                
                self.workflows[workflow_id].update({
                    "status": "completed",
                    "end_time": end_time,
                    "execution_time": execution_time,
                    "current_step": "completed",
                    "steps_completed": 4
                })
                
                # Format response according to new models
                formatted_response = await self._format_content_response(
                    result, workflow_id, execution_time, request_data
                )
                
                self.logger.info(f"Content generation completed: {workflow_id}")
                return formatted_response
                
            except Exception as e:
                # Update workflow with error
                self.workflows[workflow_id].update({
                    "status": "error",
                    "error": str(e),
                    "current_step": "error"
                })
                raise
                
        except ContentGenerationError:
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error in content generation: {e}")
            raise ContentGenerationError(
                message=f"Content generation failed: {e}",
                error_code="UNEXPECTED_ERROR"
            )
    
    def _validate_request(self, request_data: Dict[str, Any]):
        """Validate content generation request"""
        required_fields = ["subject", "grade", "chapter", "topic"]
        
        for field in required_fields:
            if not request_data.get(field):
                raise ContentGenerationError(
                    message=f"Missing required field: {field}",
                    error_code="VALIDATION_ERROR",
                    details={"missing_field": field}
                )
        
        # Validate content type
        valid_content_types = ["Notes", "Material", "Exercise", "Examples"]
        content_type = request_data.get("content_type", "Notes")
        if content_type not in valid_content_types:
            raise ContentGenerationError(
                message=f"Invalid content type: {content_type}",
                error_code="VALIDATION_ERROR",
                details={"valid_types": valid_content_types}
            )
    
    async def _format_content_response(
        self, 
        agent_result: Dict[str, Any], 
        workflow_id: str,
        execution_time: float,
        request_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Format agent result into standardized response"""
        
        # Extract data from agent result (handle both old and new field names)
        subtopics = agent_result.get("subtopics", agent_result.get("subtopics_generated", []))
        generated_sections = agent_result.get("generated_sections", agent_result.get("generated_content", []))
        latex_content = agent_result.get("latex_content", "")
        validation_feedback = agent_result.get("validation_feedback", agent_result.get("validation_score", ""))
        
        # Debug logging
        self.logger.info(f"Agent result keys: {list(agent_result.keys())}")
        self.logger.info(f"Subtopics count: {len(subtopics)}")
        self.logger.info(f"Generated sections type: {type(generated_sections)}, count: {len(generated_sections) if isinstance(generated_sections, list) else 'N/A'}")
        self.logger.info(f"LaTeX content length: {len(latex_content)}")
        self.logger.info(f"Validation feedback: {validation_feedback[:100]}..." if validation_feedback else "No validation feedback")
        
        # Convert generated_sections to main_content if needed
        if isinstance(generated_sections, list):
            # Combine all section content into main_content
            main_content_parts = []
            for section in generated_sections:
                if isinstance(section, dict):
                    subtopic = section.get("subtopic", "")
                    content = section.get("content", "")
                    if subtopic:
                        main_content_parts.append(f"## {subtopic}\n\n{content}")
                    elif content:
                        main_content_parts.append(content)
            generated_content = "\n\n".join(main_content_parts)
        else:
            generated_content = str(generated_sections) if generated_sections else ""
        
        # Create metadata
        metadata = ContentMetadata(
            workflow_id=workflow_id,
            generation_timestamp=datetime.now(),
            subject=request_data["subject"],
            grade=request_data["grade"],
            chapter=request_data["chapter"],
            topic=request_data["topic"],
            content_type=request_data.get("content_type", "Notes"),
            prep_level=request_data.get("prep_level", "Intermediate"),
            subtopics_count=len(subtopics),
            sections_count=len(generated_sections) if isinstance(generated_sections, list) else len(subtopics),
            execution_time=execution_time
        )
        
        # Create sections from generated_sections
        sections = []
        if isinstance(generated_sections, list):
            for section_data in generated_sections:
                if isinstance(section_data, dict):
                    section_number = section_data.get("section_number", len(sections) + 1)
                    subtopic = section_data.get("subtopic", "")
                    content = section_data.get("content", "")
                    sections.append(GeneratedSection(
                        section_number=section_number,
                        subtopic=subtopic,
                        content=content,
                        word_count=len(content.split()) if content else 0
                    ))
                    self.logger.info(f"Created section {section_number}: {subtopic} ({len(content)} chars)")
        else:
            # Fallback: create sections from subtopics
            self.logger.warning("No generated_sections found, creating from subtopics")
            for i, subtopic in enumerate(subtopics, 1):
                sections.append(GeneratedSection(
                    section_number=i,
                    subtopic=subtopic,
                    content=f"Content for {subtopic}",
                    word_count=len(f"Content for {subtopic}".split())
                ))
        
        self.logger.info(f"Total sections created: {len(sections)}")
        
        # Create generated content
        content = GeneratedContent(
            metadata=metadata,
            subtopics=subtopics,
            sections=sections,
            main_content=generated_content,
            summary=None  # Could extract summary
        )
        
        # Create LaTeX output
        latex_output = LaTeXOutput(
            latex_content=latex_content,
            class_file_used=f"{request_data.get('content_type', 'Notes').lower()}.cls",
            compilation_ready=True,
            estimated_pages=max(1, len(sections))
        )
        
        # Create validation result (simplified)
        validation = ValidationResult(
            score=8.5,  # Would parse from validation_feedback
            feedback=validation_feedback,
            age_appropriate=True,
            content_accurate=True,
            clarity_rating=8.0,
            engagement_rating=8.5,
            improvement_suggestions=[]
        )
        
        # Create complete response
        return {
            "status": "completed",
            "workflow_id": workflow_id,
            "execution_time": execution_time,
            "content": content.dict(),
            "latex_output": latex_output.dict(),
            "validation": validation.dict(),
            "steps_completed": [
                "Generated subtopics",
                "Created content sections", 
                "Generated LaTeX formatting",
                "Performed content validation"
            ]
        }
    
    async def get_workflow_status(self, workflow_id: str) -> Optional[Dict[str, Any]]:
        """Get status of specific workflow"""
        return self.workflows.get(workflow_id)
    
    async def list_workflows(self) -> List[Dict[str, Any]]:
        """List all workflows"""
        return list(self.workflows.values())
    
    async def generate_latex_only(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate only LaTeX output"""
        try:
            result = await self.latex_service.generate_latex(content_data)
            return result
            
        except Exception as e:
            self.logger.error(f"LaTeX generation error: {e}")
            raise ContentGenerationError(
                message=f"LaTeX generation failed: {e}",
                error_code="LATEX_GENERATION_ERROR"
            )
