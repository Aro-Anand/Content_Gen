"""
LaTeX Content Generation Utilities
"""
import asyncio
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
from config.settings import settings

class LaTeXGenerator:
    """Generate LaTeX content using the provided template"""
    
    def __init__(self):
        self.template_path = settings.LATEX_TEMPLATE_PATH
        self.output_dir = settings.BASE_DIR / "output"
        self.output_dir.mkdir(exist_ok=True)
    
    async def load_template(self) -> str:
        """Load the LaTeX template"""
        try:
            with open(self.template_path, 'r', encoding='utf-8') as f:
                return f.read()
        except FileNotFoundError:
            # Return default template if file not found
            return self._get_default_template()
    
    def _get_default_template(self, content_type: str = "Notes") -> str:
        """Get default LaTeX template based on content type"""
        class_mapping = {
            "Notes": "notes",
            "Material": "material", 
            "Exercise": "exercise",
            "Examples": "examples"
        }
        
        class_name = class_mapping.get(content_type, "notes")
        
        # Use regular string with proper escaping to avoid Python interpreting {SUBJECT} as variable
        # Double braces {{}} escape to single braces {} in Python f-strings
        template = f"""
\\documentclass{{{class_name}}}

% Document metadata
\\subject{{{{{{SUBJECT}}}}}}
\\grade{{{{{{GRADE}}}}}}
\\title{{{{{{TITLE}}}}}}
\\author{{{{{{AUTHOR}}}}}}
\\date{{{{{{DATE}}}}}}

\\begin{{document}}

\\maketitle

{{{{{{CONTENT_SECTIONS}}}}}}

\\end{{document}}
"""
        return template
    
    async def generate_latex_content(self, content_data: Dict[str, Any]) -> str:
        """Generate complete LaTeX content from data"""
        content_type = content_data.get("content_type", "Notes")
        
        # Use default template (since we're using .cls files)
        template = self._get_default_template(content_type)
        
        # Extract metadata
        subject = content_data.get("subject", "Educational Content")
        title = content_data.get("topic", "Learning Material")
        grade = content_data.get("grade", "Grade 10")
        author = content_data.get("author", "Content Generation System")
        date = datetime.now().strftime("%B %d, %Y")
        
        # Generate content sections
        content_sections = await self._generate_content_sections(content_data)
        
        # Replace template placeholders
        latex_content = template.replace("{{SUBJECT}}", subject)
        latex_content = latex_content.replace("{{TITLE}}", title)
        latex_content = latex_content.replace("{{GRADE}}", grade)
        latex_content = latex_content.replace("{{AUTHOR}}", author)
        latex_content = latex_content.replace("{{DATE}}", date)
        latex_content = latex_content.replace("{{CONTENT_SECTIONS}}", content_sections)
        
        return latex_content
    
    async def _generate_content_sections(self, content_data: Dict[str, Any]) -> str:
        """Generate LaTeX content sections from structured data"""
        sections = []
        
        # Handle sections list (from agent workflow) - PRIORITY
        if content_data.get("sections") and isinstance(content_data["sections"], list):
            print(f"[LaTeX Generator] Processing {len(content_data['sections'])} sections")
            for i, section_data in enumerate(content_data["sections"], 1):
                if isinstance(section_data, dict):
                    subtopic = section_data.get("subtopic", f"Section {i}")
                    content = section_data.get("content", "")
                    if content:
                        print(f"[LaTeX Generator] Creating section {i}: {subtopic} ({len(content)} chars)")
                        section_latex = self._create_section(subtopic, content)
                        sections.append(section_latex)
                    else:
                        print(f"[LaTeX Generator] Warning: Section {i} has no content")
            print(f"[LaTeX Generator] Generated {len(sections)} LaTeX sections")
        
        # Introduction section
        if content_data.get("introduction"):
            intro_section = self._create_section("Introduction", content_data["introduction"])
            sections.append(intro_section)
        
        # Main content sections
        if content_data.get("main_content"):
            main_sections = await self._parse_main_content(content_data["main_content"])
            sections.extend(main_sections)
        
        # Examples section
        if content_data.get("examples"):
            examples_section = self._create_examples_section(content_data["examples"])
            sections.append(examples_section)
        
        # Exercises section
        if content_data.get("exercises"):
            exercises_section = self._create_exercises_section(content_data["exercises"])
            sections.append(exercises_section)
        
        # Summary section
        if content_data.get("summary"):
            summary_section = self._create_section("Summary", content_data["summary"])
            sections.append(summary_section)
        
        # If no sections were generated, return empty string
        if not sections:
            return ""
        
        return "\n\n".join(sections)
    
    async def _parse_main_content(self, main_content: str) -> list:
        """Parse main content and create appropriate sections"""
        sections = []
        
        # Split content into logical sections
        # This is a simplified parser - in practice, you might want more sophisticated parsing
        content_parts = main_content.split("\n\n")
        current_section = None
        current_content = []
        
        for part in content_parts:
            part = part.strip()
            if not part:
                continue
            
            # Check if this looks like a section header
            if self._is_section_header(part):
                # Save previous section
                if current_section and current_content:
                    section_text = "\n".join(current_content)
                    sections.append(self._create_section(current_section, section_text))
                
                # Start new section
                current_section = part.replace("#", "").strip()
                current_content = []
            else:
                current_content.append(part)
        
        # Add final section
        if current_section and current_content:
            section_text = "\n".join(current_content)
            sections.append(self._create_section(current_section, section_text))
        
        # If no sections were found, create a single main content section
        if not sections:
            sections.append(self._create_section("Main Content", main_content))
        
        return sections
    
    def _is_section_header(self, text: str) -> bool:
        """Check if text looks like a section header"""
        return (text.startswith("#") or 
                text.isupper() or 
                (len(text.split()) <= 5 and text.endswith(":")))
    
    def _create_section(self, title: str, content: str) -> str:
        """Create a LaTeX section with frames (for Beamer/Notes)"""
        # Clean title for LaTeX
        clean_title = self._escape_latex(title)
        
        # Process content - convert markdown to LaTeX
        processed_content = self._process_markdown_to_latex(content)
        
        # Split content into frames if it's too long (for Beamer)
        frames = self._split_content_into_frames(processed_content)
        
        section_latex = f"\\section{{{clean_title}}}\n"
        
        for i, frame_content in enumerate(frames):
            frame_title = clean_title if i == 0 else f"{clean_title} (continued)"
            frame_latex = self._create_frame(frame_title, frame_content)
            section_latex += "\n" + frame_latex
        
        return section_latex
    
    def _split_content_into_frames(self, content: str, max_lines_per_frame: int = 30) -> list:
        """Split content into multiple frames if needed (for Beamer)"""
        lines = content.split("\n")
        frames = []
        current_frame = []
        line_count = 0
        
        for line in lines:
            current_frame.append(line)
            if line.strip():  # Count non-empty lines
                line_count += 1
            
            # Start new frame if current one is getting too long
            if line_count >= max_lines_per_frame:
                frames.append("\n".join(current_frame))
                current_frame = []
                line_count = 0
        
        # Add remaining content
        if current_frame:
            frames.append("\n".join(current_frame))
        
        return frames if frames else [content]
    
    def _create_frame(self, title: str, content: str) -> str:
        """Create a single LaTeX frame (content is already processed)"""
        # Clean title
        clean_title = self._escape_latex(title)
        
        frame_latex = f"""
\\begin{{frame}}{{{clean_title}}}

{content}

\\end{{frame}}"""
        
        return frame_latex
    
    def _process_markdown_to_latex(self, content: str) -> str:
        """Convert markdown content to LaTeX - simplified version"""
        import re
        
        # Remove markdown headers (we handle them at section level)
        content = re.sub(r'^#{1,6}\s+.*$', '', content, flags=re.MULTILINE)
        
        # Convert bold **text** to \textbf{text}
        content = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', content)
        
        # Convert italic *text* to \textit{text}
        content = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\\textit{\1}', content)
        
        # Convert bullet points to itemize
        lines = content.split('\n')
        processed_lines = []
        in_list = False
        
        for line in lines:
            stripped = line.strip()
            
            # Skip empty lines in lists
            if not stripped:
                if in_list:
                    processed_lines.append('\\end{itemize}')
                    in_list = False
                processed_lines.append('')
                continue
            
            # Handle bullet points
            if stripped.startswith(('- ', '* ', '• ')):
                if not in_list:
                    processed_lines.append('\\begin{itemize}')
                    in_list = True
                item_text = stripped.lstrip('- *• ').strip()
                # Escape only essential characters in item text
                item_text = self._escape_latex_minimal(item_text)
                processed_lines.append(f'    \\item {item_text}')
            else:
                if in_list:
                    processed_lines.append('\\end{itemize}')
                    in_list = False
                # Escape essential characters
                processed_lines.append(self._escape_latex_minimal(stripped))
        
        if in_list:
            processed_lines.append('\\end{itemize}')
        
        return '\n'.join(processed_lines)
    
    def _process_inline_markdown(self, text: str) -> str:
        """Process inline markdown formatting"""
        import re
        
        # First escape LaTeX special characters (BEFORE markdown conversion)
        text = self._escape_latex_minimal(text)
        
        # Then convert markdown to LaTeX commands
        # Bold: **text** or __text__
        text = re.sub(r'\*\*(.+?)\*\*', r'\\textbf{\1}', text)
        text = re.sub(r'__(.+?)__', r'\\textbf{\1}', text)
        
        # Italic: *text* or _text_
        text = re.sub(r'(?<!\*)\*(?!\*)(.+?)(?<!\*)\*(?!\*)', r'\\textit{\1}', text)
        text = re.sub(r'(?<!_)_(?!_)(.+?)(?<!_)_(?!_)', r'\\textit{\1}', text)
        
        # Code: `text`
        text = re.sub(r'`(.+?)`', r'\\texttt{\1}', text)
        
        return text
    
    def _escape_latex_minimal(self, text: str) -> str:
        """Escape only essential LaTeX special characters (not backslashes from LaTeX commands)"""
        # Only escape these characters, not backslashes that are part of LaTeX commands
        replacements = {
            "&": "\\&",
            "%": "\\%",
            "#": "\\#",
            "~": "\\textasciitilde{}",
        }
        
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        
        return text
    
    def _process_content_for_latex(self, content: str) -> str:
        """Process content for LaTeX formatting (legacy method, now uses markdown processor)"""
        return self._process_markdown_to_latex(content)
    
    def _escape_latex(self, text: str) -> str:
        """Escape special LaTeX characters for titles/headers"""
        replacements = {
            "&": "\\&",
            "%": "\\%",
            "$": "\\$",
            "#": "\\#",
        }
        
        for char, replacement in replacements.items():
            text = text.replace(char, replacement)
        
        return text
    
    def _create_examples_section(self, examples: str) -> str:
        """Create examples section with special formatting"""
        return self._create_section("Examples", examples)
    
    def _create_exercises_section(self, exercises: str) -> str:
        """Create exercises section with special formatting"""
        return self._create_section("Exercises", exercises)
    
    async def save_latex_file(self, latex_content: str, filename: str) -> Path:
        """Save LaTeX content to file"""
        if not filename.endswith(".tex"):
            filename += ".tex"
        
        output_path = self.output_dir / filename
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(latex_content)
        
        print(f"LaTeX file saved: {output_path}")
        return output_path
    
    async def generate_and_save(self, content_data: Dict[str, Any], filename: Optional[str] = None) -> Dict[str, Any]:
        """Generate LaTeX content and save to file"""
        if not filename:
            subject = content_data.get("subject", "content")
            topic = content_data.get("topic", "material")
            grade = content_data.get("grade", "general")
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"{subject}_{topic}_{grade}_{timestamp}"
        
        # Generate LaTeX content
        latex_content = await self.generate_latex_content(content_data)
        
        # Save to file
        output_path = await self.save_latex_file(latex_content, filename)
        
        return {
            "latex_content": latex_content,
            "output_path": str(output_path),
            "filename": filename + ".tex"
        }

# Global LaTeX generator instance
latex_generator = LaTeXGenerator()
