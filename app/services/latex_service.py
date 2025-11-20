"""
LaTeX generation service
"""

from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional
from app.core.config import settings
from app.core.logging import get_logger
from app.core.exceptions import LaTeXGenerationError

# Import existing LaTeX generator
import sys
sys.path.append(str(Path(__file__).parent.parent.parent))
from utils.latex_generator import LaTeXGenerator


class LaTeXService:
    """Service for LaTeX content generation"""
    
    def __init__(self):
        self.logger = get_logger("latex_service")
        self.latex_generator = LaTeXGenerator()
        
        # Ensure templates directory exists
        settings.latex_templates_dir.mkdir(parents=True, exist_ok=True)
    
    async def generate_latex(self, content_data: Dict[str, Any]) -> Dict[str, Any]:
        """Generate LaTeX content"""
        try:
            self.logger.info(f"Generating LaTeX for content: {content_data.get('subject', 'Unknown')}")
            
            # Use existing LaTeX generator
            result = await self.latex_generator.generate_and_save(content_data)
            
            return {
                "latex_content": result["latex_content"],
                "output_path": result["output_path"],
                "filename": result["filename"],
                "class_file_used": self._get_class_file_for_content_type(
                    content_data.get("content_type", "Notes")
                ),
                "compilation_ready": True
            }
            
        except Exception as e:
            self.logger.error(f"LaTeX generation failed: {e}")
            raise LaTeXGenerationError(
                message=f"Failed to generate LaTeX: {e}",
                template_type=content_data.get("content_type", "Unknown")
            )
    
    def _get_class_file_for_content_type(self, content_type: str) -> str:
        """Get appropriate class file for content type"""
        class_mapping = {
            "Notes": "notes.cls",
            "Material": "material.cls",
            "Exercise": "exercise.cls", 
            "Examples": "examples.cls"
        }
        
        return class_mapping.get(content_type, "notes.cls")
    
    async def get_available_templates(self) -> Dict[str, Any]:
        """Get information about available LaTeX templates"""
        templates_dir = settings.latex_templates_dir / "cls"
        
        templates = {}
        
        if templates_dir.exists():
            for cls_file in templates_dir.glob("*.cls"):
                template_name = cls_file.stem
                templates[template_name] = {
                    "filename": cls_file.name,
                    "path": str(cls_file),
                    "description": self._get_template_description(template_name)
                }
        
        return templates
    
    def _get_template_description(self, template_name: str) -> str:
        """Get description for template"""
        descriptions = {
            "notes": "Educational notes and presentation slides (Beamer-based)",
            "material": "Comprehensive educational materials and handouts",
            "exercise": "Problem sets and practice exercises with solutions",
            "examples": "Worked examples with step-by-step solutions"
        }
        
        return descriptions.get(template_name, f"{template_name} template")
    
    async def validate_latex_content(self, latex_content: str) -> Dict[str, Any]:
        """Validate LaTeX content (basic validation)"""
        validation_result = {
            "valid": True,
            "errors": [],
            "warnings": []
        }
        
        # Basic validation checks
        if not latex_content.strip():
            validation_result["valid"] = False
            validation_result["errors"].append("LaTeX content is empty")
        
        if "\\documentclass" not in latex_content:
            validation_result["valid"] = False
            validation_result["errors"].append("Missing \\documentclass declaration")
        
        if "\\begin{document}" not in latex_content:
            validation_result["valid"] = False
            validation_result["errors"].append("Missing \\begin{document}")
        
        if "\\end{document}" not in latex_content:
            validation_result["valid"] = False
            validation_result["errors"].append("Missing \\end{document}")
        
        # Count braces
        open_braces = latex_content.count("{")
        close_braces = latex_content.count("}")
        
        if open_braces != close_braces:
            validation_result["warnings"].append(
                f"Mismatched braces: {open_braces} open, {close_braces} close"
            )
        
        return validation_result
