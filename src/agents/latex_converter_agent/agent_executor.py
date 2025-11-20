"""
LaTeX Converter Agent Executor
"""
from typing import Dict, Any, List
from pathlib import Path
import sys
sys.path.append(str(Path(__file__).parent.parent.parent.parent))
from src.agents.base.agent import BaseA2AAgent
from .config import AGENT_CONFIG, SYSTEM_PROMPT


class LaTeXConverterAgent(BaseA2AAgent):
    """LaTeX Converter Agent for formatting educational content"""
    
    def __init__(self):
        super().__init__(
            agent_id=AGENT_CONFIG["agent_id"],
            name=AGENT_CONFIG["name"],
            description=AGENT_CONFIG["description"],
            system_prompt=SYSTEM_PROMPT,
            port=AGENT_CONFIG["port"],
            model=AGENT_CONFIG["model"],
            temperature=AGENT_CONFIG["temperature"]
        )
    
    async def process_task(
        self,
        task: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process LaTeX conversion task"""
        task_type = task.get("type", "convert_to_latex")
        subject = task.get("subject", "Unknown")
        grade = task.get("grade", "Unknown")
        chapter = task.get("chapter", "")
        topic = task.get("topic", "Unknown")
        content_type = task.get("content_type", "Notes")
        sections = task.get("sections", [])
        
        self.logger.info(
            f"Processing {task_type} task",
            extra={
                "task_type": task_type,
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "content_type": content_type,
                "sections_count": len(sections)
            }
        )
        
        if task_type == "convert_to_latex":
            # Generate LaTeX using LaTeX service
            latex_content = await self._generate_latex(
                subject, grade, chapter, topic, content_type, sections
            )
            
            self.logger.info(
                f"Generated LaTeX content",
                extra={
                    "latex_length": len(latex_content),
                    "content_type": content_type,
                    "sections_count": len(sections)
                }
            )
            
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "content_type": content_type,
                "latex_content": latex_content,
                "latex_length": len(latex_content),
                "sections_count": len(sections),
                "message": f"Generated LaTeX content ({len(latex_content)} characters)"
            }
        else:
            # Fallback response
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "topic": topic,
                "latex_content": "",
                "message": "LaTeX conversion completed"
            }
    
    async def _generate_latex(
        self,
        subject: str,
        grade: str,
        chapter: str,
        topic: str,
        content_type: str,
        sections: List[Dict[str, Any]]
    ) -> str:
        """Generate LaTeX content using LaTeX service"""
        self.logger.debug(f"Generating LaTeX for {content_type} with {len(sections)} sections")
        
        try:
            # Try to use LaTeX service
            from app.services.latex_service import LaTeXService
            latex_service = LaTeXService()
            
            # Prepare content data
            content_data = {
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "content_type": content_type,
                "sections": sections,
                "subtopics": [section.get("subtopic", "") for section in sections]
            }
            
            result = await latex_service.generate_latex(content_data)
            latex_content = result.get("latex_content", "")
            
            if latex_content:
                self.logger.debug(f"Successfully generated LaTeX using service ({len(latex_content)} characters)")
                return latex_content
            else:
                self.logger.warning("LaTeX service returned empty content, using fallback")
                return self._generate_latex_fallback(subject, grade, chapter, topic, content_type, sections)
                
        except Exception as e:
            self.logger.error(f"Error using LaTeX service: {e}", exc_info=True)
            self.logger.info("Using fallback LaTeX generation")
            return self._generate_latex_fallback(subject, grade, chapter, topic, content_type, sections)
    
    def _generate_latex_fallback(
        self,
        subject: str,
        grade: str,
        chapter: str,
        topic: str,
        content_type: str,
        sections: List[Dict[str, Any]]
    ) -> str:
        """Fallback LaTeX generation"""
        # Map content type to class file
        class_mapping = {
            "Notes": "notes",
            "Material": "material",
            "Exercise": "exercise",
            "Examples": "examples"
        }
        class_name = class_mapping.get(content_type, "notes")
        
        # Build LaTeX document
        latex_parts = [
            f"\\documentclass{{{class_name}}}",
            f"\\subject{{{subject}}}",
            f"\\grade{{{grade}}}",
            f"\\title{{{topic}}}",
            f"\\author{{Content Generation System}}",
            f"\\date{{\\today}}",
            "",
            "\\begin{document}",
            "\\maketitle",
            ""
        ]
        
        # Add sections
        for section in sections:
            subtopic = section.get("subtopic", "")
            content = section.get("content", "")
            
            if subtopic:
                latex_parts.append(f"\\section{{{subtopic}}}")
            if content:
                # Basic content formatting (escape special characters)
                content_escaped = content.replace("\\", "\\textbackslash{}").replace("{", "\\{").replace("}", "\\}")
                latex_parts.append(content_escaped)
                latex_parts.append("")
        
        latex_parts.append("\\end{document}")
        
        latex_content = "\n".join(latex_parts)
        self.logger.debug(f"Generated fallback LaTeX ({len(latex_content)} characters)")
        return latex_content

