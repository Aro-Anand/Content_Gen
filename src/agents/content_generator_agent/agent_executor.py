"""
Content Generator Agent Executor
"""
from typing import Dict, Any
from langchain_core.messages import SystemMessage, HumanMessage
from src.agents.base.agent import BaseA2AAgent
from .config import AGENT_CONFIG, SYSTEM_PROMPT


class ContentGeneratorAgent(BaseA2AAgent):
    """Content Generator Agent for creating educational content"""
    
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
        """Process content generation task"""
        task_type = task.get("type", "generate_content")
        subject = task.get("subject", "Unknown")
        grade = task.get("grade", "Unknown")
        chapter = task.get("chapter", "")
        topic = task.get("topic", "Unknown")
        subtopic = task.get("subtopic", "")
        content_type = task.get("content_type", "Notes")
        prep_level = task.get("prep_level", "Intermediate")
        
        self.logger.info(
            f"Processing {task_type} task",
            extra={
                "task_type": task_type,
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "subtopic": subtopic,
                "content_type": content_type,
                "prep_level": prep_level
            }
        )
        
        if task_type == "generate_content":
            # Generate actual content
            content = await self._generate_content(
                subject, grade, chapter, topic, subtopic, content_type, prep_level
            )
            
            self.logger.info(
                f"Generated content for subtopic: {subtopic}",
                extra={
                    "content_length": len(content),
                    "subtopic": subtopic
                }
            )
            
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "subtopic": subtopic,
                "content": content,
                "content_length": len(content),
                "content_type": content_type,
                "prep_level": prep_level,
                "message": f"Generated {len(content)} characters of content for {subtopic}"
            }
        else:
            # Generic response
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "grade": grade,
                "topic": topic,
                "generated_content": f"Educational content for {subject} - {topic}",
                "message": "Content generation completed"
            }
    
    async def _generate_content(
        self,
        subject: str,
        grade: str,
        chapter: str,
        topic: str,
        subtopic: str,
        content_type: str,
        prep_level: str
    ) -> str:
        """Generate educational content using LLM"""
        self.logger.debug(f"Generating content for {subject} - {subtopic}")
        
        content_prompt = f"""
        Generate comprehensive educational content for the following:

        Subject: {subject}
        Grade: {grade}
        Chapter: {chapter}
        Topic: {topic}
        Subtopic: {subtopic}
        Content Type: {content_type}
        Preparation Level: {prep_level}

        Create detailed educational material that includes:
        1. Clear explanation of the concept
        2. Examples and illustrations relevant to {grade} level
        3. Key points and important information
        4. Real-world applications if applicable
        5. Visual descriptions or diagrams when helpful

        Make the content engaging, age-appropriate, and suitable for {prep_level} level students.
        Format the content in a clear, structured manner suitable for {content_type.lower()}.

        Return the content directly without any introduction or explanation text.
        """
        
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=f"You are an expert {subject} teacher creating {content_type.lower()} for {grade} students at {prep_level} level. Create clear, engaging, and educational content."),
                HumanMessage(content=content_prompt)
            ])
            
            content = response.content.strip()
            self.logger.debug(f"Successfully generated {len(content)} characters of content")
            return content
            
        except Exception as e:
            self.logger.error(f"Error generating content: {e}", exc_info=True)
            return f"Error generating content for {subtopic}: {str(e)}"

