"""
Subject Specialized Agent Executor
"""
import json
from typing import Dict, Any, List
from langchain_core.messages import SystemMessage, HumanMessage
from src.agents.base.agent import BaseA2AAgent
from .config import AGENT_CONFIG, SYSTEM_PROMPT


class SubjectSpecializedAgent(BaseA2AAgent):
    """Subject Specialized Agent for analyzing educational content and generating subtopics"""
    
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
        """Process subject analysis task and generate subtopics"""
        task_type = task.get("type", "analyze_subject")
        subject = task.get("subject", "Unknown")
        grade = task.get("grade", "Unknown")
        chapter = task.get("chapter", "")
        topic = task.get("topic", "Unknown")
        prep_level = task.get("prep_level", "Intermediate")
        
        self.logger.info(
            f"Processing {task_type} task",
            extra={
                "task_type": task_type,
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "prep_level": prep_level
            }
        )
        
        if task_type == "analyze_subject":
            # Generate subtopics
            subtopics = await self._generate_subtopics(subject, grade, chapter, topic, prep_level)
            
            self.logger.info(
                f"Generated {len(subtopics)} subtopics",
                extra={
                    "subtopics_count": len(subtopics),
                    "subtopics": subtopics
                }
            )
            
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "subtopics": subtopics,
                "subtopics_count": len(subtopics),
                "prep_level": prep_level,
                "message": f"Generated {len(subtopics)} subtopics for {topic}"
            }
        else:
            # Generic analysis
            return {
                "agent": self.agent_id,
                "status": "completed",
                "subject": subject,
                "grade": grade,
                "topic": topic,
                "subject_analysis": f"Analysis for {subject} - {topic}",
                "message": "Subject analysis completed"
            }
    
    async def _generate_subtopics(
        self,
        subject: str,
        grade: str,
        chapter: str,
        topic: str,
        prep_level: str
    ) -> List[str]:
        """Generate subtopics using LLM"""
        self.logger.debug(f"Generating subtopics for {subject} - {topic}")
        
        subtopics_prompt = f"""
        Generate 5-8 relevant subtopics for the chapter "{chapter}" and topic "{topic}"
        in {subject} for {grade} students.

        Focus on {prep_level} level preparation.

        Return ONLY a JSON array of subtopic strings, one per line, without any explanation or markdown formatting.
        Example format:
        ["Subtopic 1", "Subtopic 2", "Subtopic 3"]

        Make sure the subtopics are:
        - Relevant to the topic
        - Appropriate for {grade} level
        - Suitable for {prep_level} preparation
        - Sequentially logical
        """
        
        try:
            response = await self.llm.ainvoke([
                SystemMessage(content=f"You are an expert {subject} teacher creating curriculum for {grade} students at {prep_level} level."),
                HumanMessage(content=subtopics_prompt)
            ])
            
            # Parse response
            content = response.content.strip()
            
            # Try to extract JSON array
            subtopics = []
            try:
                # Remove markdown code blocks if present
                if "```" in content:
                    content = content.split("```")[1]
                    if content.startswith("json"):
                        content = content[4:]
                content = content.strip()
                
                # Try parsing as JSON
                subtopics = json.loads(content)
                if not isinstance(subtopics, list):
                    subtopics = [subtopics]
            except json.JSONDecodeError:
                # Fallback: extract from text
                lines = [line.strip().strip('"').strip("'").strip("- •").strip() 
                        for line in content.split("\n") 
                        if line.strip() and not line.strip().startswith("[") and not line.strip().startswith("]")]
                subtopics = [line for line in lines if line and len(line) > 3][:8]
            
            # Ensure we have at least some subtopics
            if not subtopics:
                # Fallback subtopics
                subtopics = [
                    f"Introduction to {topic}",
                    f"Basic Concepts of {topic}",
                    f"Key Principles of {topic}",
                    f"Applications of {topic}",
                    f"Problem Solving with {topic}"
                ]
            
            self.logger.debug(f"Successfully generated {len(subtopics)} subtopics")
            return subtopics[:8]  # Limit to 8 subtopics
            
        except Exception as e:
            self.logger.error(f"Error generating subtopics: {e}", exc_info=True)
            # Return fallback subtopics
            return [
                f"Introduction to {topic}",
                f"Basic Concepts of {topic}",
                f"Key Principles of {topic}",
                f"Applications of {topic}",
                f"Problem Solving with {topic}"
            ]

