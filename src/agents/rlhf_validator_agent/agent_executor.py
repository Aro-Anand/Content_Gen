"""
RLHF Validator Agent Executor
Validates and improves generated educational content
"""
import re
from typing import Dict, Any, Optional
from langgraph.graph import StateGraph, END

from src.agents.base.agent import BaseA2AAgent, AgentState
from .config import AGENT_CONFIG, SYSTEM_PROMPT, VALIDATION_THRESHOLDS, CRITERIA_WEIGHTS


class RLHFValidatorAgent(BaseA2AAgent):
    """
    RLHF Validator Agent that validates and improves content quality
    
    This agent:
    - Validates content using multiple criteria
    - Provides detailed scoring and feedback
    - Suggests improvements
    - Can enhance content that doesn't meet standards
    """
    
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
    
    def _build_workflow(self):
        """Build LangGraph workflow for validation"""
        workflow = StateGraph(AgentState)
        
        # Validation workflow nodes
        workflow.add_node("extract_content", self._extract_content_node)
        workflow.add_node("validate", self._validate_node)
        workflow.add_node("enhance", self._enhance_node)
        workflow.add_node("finalize", self._finalize_node)
        
        # Set entry point
        workflow.set_entry_point("extract_content")
        
        # Define workflow edges
        workflow.add_edge("extract_content", "validate")
        
        # Conditional edge: if score < 8, enhance; otherwise finalize
        workflow.add_conditional_edges(
            "validate",
            self._should_enhance,
            {
                "enhance": "enhance",
                "finalize": "finalize"
            }
        )
        
        workflow.add_edge("enhance", "finalize")
        workflow.add_edge("finalize", END)
        
        self.workflow = workflow.compile()
    
    async def _extract_content_node(self, state: AgentState) -> AgentState:
        """Extract content from task"""
        try:
            task = state.current_task or {}
            
            # Extract content to validate
            content = (
                task.get("generated_content") or
                task.get("validation_result") or
                task.get("content") or
                task.get("scaffolded_content") or
                ""
            )
            
            state.metadata["content_to_validate"] = content
            state.metadata["subject"] = task.get("subject", "General")
            state.metadata["grade"] = task.get("grade", "Unknown")
            state.metadata["topic"] = task.get("topic", "")
            state.metadata["chapter"] = task.get("chapter", "")
            
            self.logger.info(
                f"Extracted content for validation: "
                f"{state.metadata['subject']} - {state.metadata['topic']}"
            )
            
        except Exception as e:
            state.error = f"Content extraction error: {e}"
            self.logger.error(state.error)
        
        return state
    
    async def _validate_node(self, state: AgentState) -> AgentState:
        """Validate content using RLHF criteria"""
        try:
            content = state.metadata.get("content_to_validate", "")
            subject = state.metadata.get("subject")
            grade = state.metadata.get("grade")
            topic = state.metadata.get("topic")
            
            # Create validation prompt
            validation_prompt = f"""
Validate the following educational content:

Subject: {subject}
Grade: {grade}
Topic: {topic}

Content:
{content}

Evaluate this content using the following criteria (rate each 0-10):

1. **Factual Accuracy**: Are all facts correct and up-to-date?
2. **Clarity**: Is the content clear and easy to understand?
3. **Pedagogical Quality**: Does it follow sound teaching principles?
4. **Engagement**: Is the content engaging for the target audience?
5. **Age-Appropriateness**: Is the language suitable for {grade}?
6. **Completeness**: Does it cover the topic comprehensively?
7. **Examples & Exercises**: Are there sufficient, relevant examples?

Provide your evaluation in this exact format:

SCORES:
Factual Accuracy: [score]/10 - [brief justification]
Clarity: [score]/10 - [brief justification]
Pedagogical Quality: [score]/10 - [brief justification]
Engagement: [score]/10 - [brief justification]
Age-Appropriateness: [score]/10 - [brief justification]
Completeness: [score]/10 - [brief justification]
Examples & Exercises: [score]/10 - [brief justification]

OVERALL SCORE: [average]/10

STRENGTHS:
- [strength 1]
- [strength 2]
- [strength 3]

AREAS FOR IMPROVEMENT:
- [area 1]
- [area 2]
- [area 3]

SPECIFIC CORRECTIONS:
[List any factual errors or necessary corrections]

QUALITY LEVEL: [Excellent/Good/Acceptable/Needs Improvement/Poor]
"""
            
            # Get validation from LLM
            validation_result = await self.llm_invoke(validation_prompt)
            
            # Parse scores
            scores = self._parse_validation_scores(validation_result)
            overall_score = scores.get("overall", 0.0)
            
            state.metadata["validation_result"] = validation_result
            state.metadata["scores"] = scores
            state.metadata["overall_score"] = overall_score
            state.metadata["quality_level"] = self._determine_quality_level(
                overall_score
            )
            
            self.logger.info(
                f"Validation complete: "
                f"Overall Score = {overall_score:.2f}/10 "
                f"({state.metadata['quality_level']})"
            )
            
        except Exception as e:
            state.error = f"Validation error: {e}"
            self.logger.error(state.error)
        
        return state
    
    def _parse_validation_scores(
        self,
        validation_text: str
    ) -> Dict[str, float]:
        """Parse validation scores from LLM response"""
        scores = {}
        
        # Parse individual criterion scores
        criteria = [
            "factual_accuracy",
            "clarity",
            "pedagogical_quality",
            "engagement",
            "age_appropriateness",
            "completeness",
            "examples_exercises"
        ]
        
        for criterion in criteria:
            # Look for patterns like "Criterion: 8/10" or "Criterion: 8.5"
            pattern = rf"{criterion.replace('_', '[ -]?')}[:\s]+(\d+(?:\.\d+)?)"
            match = re.search(pattern, validation_text, re.IGNORECASE)
            if match:
                scores[criterion] = float(match.group(1))
        
        # Parse overall score
        overall_match = re.search(
            r"OVERALL SCORE[:\s]+(\d+(?:\.\d+)?)",
            validation_text,
            re.IGNORECASE
        )
        if overall_match:
            scores["overall"] = float(overall_match.group(1))
        else:
            # Calculate weighted average if overall not found
            if scores:
                weighted_sum = sum(
                    scores.get(k, 0) * CRITERIA_WEIGHTS.get(k, 1.0)
                    for k in criteria
                )
                weight_total = sum(
                    CRITERIA_WEIGHTS.get(k, 1.0)
                    for k in criteria
                    if k in scores
                )
                scores["overall"] = (
                    weighted_sum / weight_total if weight_total > 0 else 0.0
                )
        
        return scores
    
    def _determine_quality_level(self, score: float) -> str:
        """Determine quality level from score"""
        for level, threshold in VALIDATION_THRESHOLDS.items():
            if score >= threshold:
                return level.replace("_", " ").title()
        return "Poor"
    
    def _should_enhance(self, state: AgentState) -> str:
        """Determine if content needs enhancement"""
        overall_score = state.metadata.get("overall_score", 0.0)
        
        # Enhance if score is below 8.0
        if overall_score < 8.0:
            return "enhance"
        return "finalize"
    
    async def _enhance_node(self, state: AgentState) -> AgentState:
        """Enhance content based on validation feedback"""
        try:
            content = state.metadata.get("content_to_validate", "")
            validation = state.metadata.get("validation_result", "")
            subject = state.metadata.get("subject")
            grade = state.metadata.get("grade")
            topic = state.metadata.get("topic")
            
            enhancement_prompt = f"""
Based on the validation feedback below, create an enhanced version of the educational content.

Original Content:
{content}

Validation Feedback:
{validation}

Create an improved version that:
1. Addresses all identified weaknesses
2. Implements suggested corrections
3. Maintains all existing strengths
4. Ensures factual accuracy
5. Enhances clarity and engagement
6. Adds more examples or exercises if needed
7. Is appropriate for {grade} students

Enhanced Content:
"""
            
            enhanced_content = await self.llm_invoke(enhancement_prompt)
            
            state.metadata["enhanced_content"] = enhanced_content
            state.metadata["was_enhanced"] = True
            
            self.logger.info("Content enhanced based on validation feedback")
            
        except Exception as e:
            state.error = f"Enhancement error: {e}"
            self.logger.error(state.error)
        
        return state
    
    async def _finalize_node(self, state: AgentState) -> AgentState:
        """Finalize validation results"""
        try:
            result = {
                "agent": self.agent_id,
                "status": "completed",
                "overall_score": state.metadata.get("overall_score", 0.0),
                "quality_level": state.metadata.get("quality_level", "Unknown"),
                "scores": state.metadata.get("scores", {}),
                "validation_result": state.metadata.get("validation_result", ""),
                "original_content": state.metadata.get("content_to_validate", ""),
                "subject": state.metadata.get("subject"),
                "grade": state.metadata.get("grade"),
                "topic": state.metadata.get("topic"),
                "was_enhanced": state.metadata.get("was_enhanced", False)
            }
            
            # Include enhanced content if it was enhanced
            if state.metadata.get("was_enhanced"):
                result["enhanced_content"] = state.metadata.get("enhanced_content")
                result["final_content"] = result["enhanced_content"]
            else:
                result["final_content"] = result["original_content"]
            
            state.result = result
            
        except Exception as e:
            state.error = f"Finalization error: {e}"
            self.logger.error(state.error)
        
        return state
    
    async def process_task(
        self,
        task: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process validation task"""
        # This is called by the base class through the workflow
        # The workflow handles the actual processing
        return {"status": "processed_by_workflow"}


# Main entry point for running the agent standalone
if __name__ == "__main__":
    import asyncio
    
    async def main():
        agent = RLHFValidatorAgent()
        await agent.start()
        
        print(f"RLHF Validator Agent started on port {agent.port}")
        print("Press Ctrl+C to stop...")
        
        try:
            # Keep running
            while agent.is_running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping agent...")
            await agent.stop()
    
    asyncio.run(main())

