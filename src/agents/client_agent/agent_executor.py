"""
Client Agent Executor - Orchestrates the content generation workflow
"""
import asyncio
import json
from typing import Dict, Any, Optional, List
from langgraph.graph import StateGraph, END
from langchain_core.messages import SystemMessage, HumanMessage

from src.agents.base.agent import BaseA2AAgent, AgentState
from .config import AGENT_CONFIG, SYSTEM_PROMPT, AGENT_ENDPOINTS, WORKFLOW_CONFIG
from .agent_communicator import AgentCommunicator
from .a2a_client import A2AClient


class ClientAgent(BaseA2AAgent):
    """
    Client Agent that orchestrates the entire content generation workflow
    
    This agent:
    - Receives content generation requests
    - Coordinates with specialized agents via A2A protocol
    - Manages workflow execution and error handling
    - Aggregates results and provides final output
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
        
        # Workflow tracking
        self.active_workflows: Dict[str, Dict[str, Any]] = {}
        self.agent_endpoints = AGENT_ENDPOINTS
        
        # Agent communication
        self.agent_communicator = AgentCommunicator(
            agent_endpoints=AGENT_ENDPOINTS,
            timeout=WORKFLOW_CONFIG["timeout_per_step"]
        )
        
        # A2A communication client
        self.a2a_client = A2AClient(self.agent_id, timeout=WORKFLOW_CONFIG.get("timeout_per_step", 60.0))
        
        # Agent discovery cache
        self.discovered_agents: Dict[str, Dict[str, Any]] = {}
    
    def _build_workflow(self):
        """Build LangGraph workflow for orchestration"""
        workflow = StateGraph(AgentState)
        
        # Workflow nodes
        workflow.add_node("initialize", self._initialize_workflow_node)
        workflow.add_node("discover", self._discover_agents_node)
        workflow.add_node("coordinate", self._coordinate_agents_node)
        workflow.add_node("finalize", self._finalize_workflow_node)
        
        # Set entry point
        workflow.set_entry_point("initialize")
        
        # Define edges
        workflow.add_edge("initialize", "discover")
        workflow.add_edge("discover", "coordinate")
        workflow.add_edge("coordinate", "finalize")
        workflow.add_edge("finalize", END)
        
        self.workflow = workflow.compile()
    
    async def _initialize_workflow_node(self, state: AgentState) -> AgentState:
        """Initialize workflow tracking"""
        try:
            task = state.current_task or {}
            workflow_id = f"workflow_{int(asyncio.get_event_loop().time() * 1000)}"
            
            state.metadata["workflow_id"] = workflow_id
            state.metadata["start_time"] = asyncio.get_event_loop().time()
            state.metadata["current_step"] = 0
            state.metadata["total_steps"] = 6  # Added discovery step
            state.metadata["step_results"] = {}
            state.metadata["use_remote_agents"] = True  # Flag to enable remote agent usage
            
            # Track workflow
            self.active_workflows[workflow_id] = {
                "status": "running",
                "request": task,
                "start_time": state.metadata["start_time"],
                "steps_completed": 0
            }
            
            self.logger.info(f"Initialized workflow {workflow_id}")
            
        except Exception as e:
            state.error = f"Workflow initialization error: {e}"
            self.logger.error(state.error)
        
        return state
    
    async def _discover_agents_node(self, state: AgentState) -> AgentState:
        """Discover available remote agents"""
        try:
            workflow_id = state.metadata.get("workflow_id", "unknown")
            
            self.logger.info("Step 0: Discovering remote agents...")
            
            # Discover all agents
            self.discovered_agents = await self.a2a_client.discover_all_agents(self.agent_endpoints)
            
            # Count online agents
            online_agents = [
                agent_id for agent_id, info in self.discovered_agents.items() 
                if info.get('status') == 'online'
            ]
            
            self.logger.info(f"Agent discovery completed: {len(online_agents)}/{len(self.agent_endpoints)} agents online")
            
            # Store discovery results
            state.metadata["discovered_agents"] = self.discovered_agents
            state.metadata["online_agents"] = online_agents
            state.metadata["current_step"] = 1
            
            # Decide whether to use remote agents or fallback to LLM
            if len(online_agents) == 0:
                self.logger.warning("No remote agents available, will use LLM fallback")
                state.metadata["use_remote_agents"] = False
            else:
                self.logger.info(f"Will use {len(online_agents)} remote agents for content generation")
                state.metadata["use_remote_agents"] = True
            
        except Exception as e:
            state.error = f"Agent discovery error: {e}"
            self.logger.error(state.error)
            # Fallback to LLM if discovery fails
            state.metadata["use_remote_agents"] = False
        
        return state
    
    async def _coordinate_agents_node(self, state: AgentState) -> AgentState:
        """Coordinate with specialized agents and generate actual content"""
        try:
            task = state.current_task or {}
            workflow_id = state.metadata.get("workflow_id", "unknown")

            # Extract parameters
            subject = task.get("subject", "Mathematics")
            grade = task.get("grade", "grade_10").replace("grade_", "Grade ")
            chapter = task.get("chapter", "General")
            topic = task.get("topic", "General Topic")
            content_type = task.get("content_type", "Notes")
            prep_level = task.get("prep_level", "Intermediate")
            
            use_remote_agents = state.metadata.get("use_remote_agents", False)
            online_agents = state.metadata.get("online_agents", [])
            
            if use_remote_agents:
                self.logger.info(f"Using remote agents for content generation: {online_agents}")
                result = await self._coordinate_with_remote_agents(
                    subject, grade, chapter, topic, content_type, prep_level, workflow_id, online_agents
                )
            else:
                self.logger.info("Using LLM fallback for content generation")
                result = await self._coordinate_with_llm_fallback(
                    subject, grade, chapter, topic, content_type, prep_level, workflow_id
                )

            state.metadata["coordination_result"] = result
            state.metadata["current_step"] = 5

            self.logger.info(f"Content generation completed for workflow {workflow_id}")

        except Exception as e:
            state.error = f"Content generation error: {e}"
            self.logger.error(state.error)

        return state
    
    async def _coordinate_with_remote_agents(
        self, subject: str, grade: str, chapter: str, topic: str, 
        content_type: str, prep_level: str, workflow_id: str, online_agents: List[str]
    ) -> Dict[str, Any]:
        """Coordinate content generation using remote agents"""
        
        # Step 1: Subject Analysis (if subject agent is online)
        subtopics = []
        if "subject_specialized_agent" in online_agents:
            self.logger.info("Step 1: Using Subject Specialized Agent for topic analysis")
            
            subject_task = {
                "type": "analyze_subject",
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "prep_level": prep_level
            }
            
            subject_result = await self.a2a_client.send_task_to_agent(
                self.agent_endpoints["subject_specialized_agent"],
                subject_task
            )
            
            if subject_result and subject_result.get("status") == "success":
                # Extract result from A2A response
                result_data = subject_result.get("result", {})
                self.logger.debug(f"Subject agent result data: {result_data}")
                
                if isinstance(result_data, dict):
                    subtopics = result_data.get("subtopics", [])
                elif isinstance(result_data, list):
                    subtopics = result_data
                else:
                    subtopics = []
                
                self.logger.info(
                    f"Subject agent generated {len(subtopics)} subtopics",
                    extra={"subtopics": subtopics, "result_data_keys": list(result_data.keys()) if isinstance(result_data, dict) else []}
                )
                
                # If no subtopics, fallback to LLM
                if not subtopics:
                    self.logger.warning("Subject agent returned empty subtopics, using LLM fallback")
                    subtopics = await self._generate_subtopics_llm(subject, grade, chapter, topic, prep_level)
            else:
                self.logger.warning(f"Subject agent failed (status: {subject_result.get('status') if subject_result else 'None'}), using LLM fallback for subtopics")
                subtopics = await self._generate_subtopics_llm(subject, grade, chapter, topic, prep_level)
        else:
            self.logger.info("Step 1: Subject agent offline, using LLM for subtopics")
            subtopics = await self._generate_subtopics_llm(subject, grade, chapter, topic, prep_level)

        # Ensure we have subtopics before proceeding
        if not subtopics:
            self.logger.error("No subtopics generated, cannot proceed with content generation")
            subtopics = await self._generate_subtopics_llm(subject, grade, chapter, topic, prep_level)
        
        self.logger.info(f"Proceeding with {len(subtopics)} subtopics: {subtopics}")

        # Step 2: Content Generation (if content generator is online)
        generated_content = []
        if "content_generator_agent" in online_agents and subtopics:
            self.logger.info(f"Step 2: Using Content Generator Agent for {len(subtopics[:5])} subtopics")
            
            for i, subtopic in enumerate(subtopics[:5], 1):
                self.logger.info(f"Step 2.{i}: Generating content for subtopic: {subtopic}")
                
                content_task = {
                    "type": "generate_content",
                    "subject": subject,
                    "grade": grade,
                    "chapter": chapter,
                    "topic": topic,
                    "subtopic": subtopic,
                    "content_type": content_type,
                    "prep_level": prep_level
                }
                
                self.logger.debug(f"Sending content task to agent: {content_task}")
                
                content_result = await self.a2a_client.send_task_to_agent(
                    self.agent_endpoints["content_generator_agent"],
                    content_task
                )
                
                self.logger.debug(f"Content agent response: {content_result}")
                
                if content_result and content_result.get("status") == "success":
                    # Extract result from A2A response
                    result_data = content_result.get("result", {})
                    if isinstance(result_data, dict):
                        content_text = result_data.get("content", "")
                    elif isinstance(result_data, str):
                        content_text = result_data
                    else:
                        content_text = str(result_data)
                    
                    if content_text:
                        generated_content.append({
                            "subtopic": subtopic,
                            "content": content_text,
                            "section_number": i
                        })
                        self.logger.info(f"Step 2.{i}: Generated {len(content_text)} characters of content")
                    else:
                        self.logger.warning(f"Step 2.{i}: Content agent returned empty content, using LLM fallback")
                        content = await self._generate_content_llm(subject, grade, chapter, topic, subtopic, content_type, prep_level)
                        generated_content.append({
                            "subtopic": subtopic,
                            "content": content,
                            "section_number": i
                        })
                else:
                    self.logger.warning(f"Step 2.{i}: Content agent failed, using LLM fallback for subtopic: {subtopic}")
                    # Fallback to LLM for this subtopic
                    content = await self._generate_content_llm(subject, grade, chapter, topic, subtopic, content_type, prep_level)
                    generated_content.append({
                        "subtopic": subtopic,
                        "content": content,
                        "section_number": i
                    })
        else:
            if not subtopics:
                self.logger.warning("Step 2: No subtopics available, cannot generate content")
            else:
                self.logger.info(f"Step 2: Content generator offline, using LLM for {len(subtopics)} subtopics")
            generated_content = await self._generate_all_content_llm(subject, grade, chapter, topic, subtopics, content_type, prep_level)
        
        self.logger.info(f"Step 2 completed: Generated content for {len(generated_content)} sections")

        # Step 3: LaTeX Conversion (if LaTeX agent is online)
        latex_content = ""
        if not generated_content:
            self.logger.warning("Step 3: No content to convert to LaTeX")
            latex_content = ""
        elif "latex_converter_agent" in online_agents:
            self.logger.info(f"Step 3: Using LaTeX Converter Agent for {len(generated_content)} sections")
            
            latex_task = {
                "type": "convert_to_latex",
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "content_type": content_type,
                "sections": generated_content
            }
            
            self.logger.debug(f"Sending LaTeX task to agent: {latex_task.get('type')}, sections: {len(generated_content)}")
            
            latex_result = await self.a2a_client.send_task_to_agent(
                self.agent_endpoints["latex_converter_agent"],
                latex_task
            )
            
            self.logger.debug(f"LaTeX agent response status: {latex_result.get('status') if latex_result else 'None'}")
            
            if latex_result and latex_result.get("status") == "success":
                # Extract result from A2A response
                result_data = latex_result.get("result", {})
                if isinstance(result_data, dict):
                    latex_content = result_data.get("latex_content", "")
                elif isinstance(result_data, str):
                    latex_content = result_data
                else:
                    latex_content = ""
                
                if latex_content:
                    self.logger.info(f"Step 3: Generated LaTeX content ({len(latex_content)} characters)")
                else:
                    self.logger.warning("LaTeX agent returned empty content, using LLM fallback")
                    latex_content = await self._generate_latex_llm(subject, grade, chapter, topic, generated_content, content_type)
            else:
                self.logger.warning("LaTeX agent failed, using LLM fallback")
                latex_content = await self._generate_latex_llm(subject, grade, chapter, topic, generated_content, content_type)
        else:
            self.logger.info(f"Step 3: LaTeX agent offline, using LLM for {len(generated_content)} sections")
            latex_content = await self._generate_latex_llm(subject, grade, chapter, topic, generated_content, content_type)
        
        if latex_content:
            self.logger.info(f"Step 3 completed: Generated LaTeX ({len(latex_content)} characters)")
        else:
            self.logger.error("Step 3 failed: No LaTeX content generated")

        # Step 4: Validation (if RLHF validator is online)
        validation_feedback = ""
        if "rlhf_validator_agent" in online_agents:
            self.logger.info("Step 4: Using RLHF Validator Agent")
            
            validation_task = {
                "type": "validate_content",
                "subject": subject,
                "grade": grade,
                "topic": topic,
                "content_type": content_type,
                "content_sections": generated_content
            }
            
            validation_result = await self.a2a_client.send_task_to_agent(
                self.agent_endpoints["rlhf_validator_agent"],
                validation_task
            )
            
            if validation_result and validation_result.get("status") == "success":
                validation_feedback = validation_result.get("result", {}).get("feedback", "")
            else:
                validation_feedback = await self._generate_validation_llm(subject, grade, topic, content_type, generated_content)
        else:
            self.logger.info("Step 4: Validator agent offline, using LLM")
            validation_feedback = await self._generate_validation_llm(subject, grade, topic, content_type, generated_content)

        return {
            "workflow_id": workflow_id,
            "status": "completed",
            "subject": subject,
            "grade": grade,
            "chapter": chapter,
            "topic": topic,
            "subtopics": subtopics,
            "generated_sections": generated_content,
            "latex_content": latex_content,
            "validation_feedback": validation_feedback,
            "steps_completed": [
                "Discovered remote agents",
                "Generated subtopics (remote/LLM)",
                "Created content sections (remote/LLM)",
                "Generated LaTeX formatting (remote/LLM)",
                "Performed content validation (remote/LLM)"
            ],
            "agents_used": online_agents,
            "agent_usage": {
                "available_agents": len(online_agents),
                "total_agents": len(self.agent_endpoints),
                "agents_used": online_agents,
                "fallback_steps": []
            }
        }
    
    async def _coordinate_with_llm_fallback(
        self, subject: str, grade: str, chapter: str, topic: str, 
        content_type: str, prep_level: str, workflow_id: str
    ) -> Dict[str, Any]:
        """Fallback coordination using only LLM (original implementation)"""
        
        # Step 1: Generate subtopics using LLM
        self.logger.info(f"Step 1: Generating subtopics for {topic}")
        subtopics = await self._generate_subtopics_llm(subject, grade, chapter, topic, prep_level)

        # Step 2: Generate content for each subtopic
        generated_content = await self._generate_all_content_llm(subject, grade, chapter, topic, subtopics, content_type, prep_level)

        # Step 3: Generate LaTeX content
        latex_content = await self._generate_latex_llm(subject, grade, chapter, topic, generated_content, content_type)

        # Step 4: Generate validation feedback
        validation_feedback = await self._generate_validation_llm(subject, grade, topic, content_type, generated_content)

        return {
            "workflow_id": workflow_id,
            "status": "completed",
            "subject": subject,
            "grade": grade,
            "chapter": chapter,
            "topic": topic,
            "subtopics": subtopics,
            "generated_sections": generated_content,
            "latex_content": latex_content,
            "validation_feedback": validation_feedback,
            "steps_completed": [
                "Generated subtopics (LLM fallback)",
                "Created content sections (LLM fallback)",
                "Generated LaTeX formatting (LLM fallback)",
                "Performed content validation (LLM fallback)"
            ],
            "agents_used": [],
            "agent_usage": {
                "available_agents": 0,
                "total_agents": len(self.agent_endpoints),
                "agents_used": [],
                "fallback_steps": ["subject_analysis", "content_generation", "latex_conversion", "content_validation"]
            }
        }
    
    # Helper methods for LLM fallback operations
    async def _generate_subtopics_llm(self, subject: str, grade: str, chapter: str, topic: str, prep_level: str) -> List[str]:
        """Generate subtopics using LLM"""
        subtopics_prompt = f"""
        Generate 5-8 relevant subtopics for the chapter "{chapter}" and topic "{topic}"
        in {subject} for {grade} students.

        Focus on {prep_level} level preparation.

        Return only a JSON array of subtopic strings, like:
        ["Subtopic 1", "Subtopic 2", "Subtopic 3", ...]
        """

        subtopics_response = await self.llm.ainvoke([
            SystemMessage(content=f"You are an expert {subject} curriculum designer for {grade} students."),
            HumanMessage(content=subtopics_prompt)
        ])

        subtopics = []
        try:
            # Try to parse as JSON
            subtopics = json.loads(subtopics_response.content.strip())
            if not isinstance(subtopics, list):
                subtopics = [subtopics_response.content.strip()]
        except:
            # Fallback: split by newlines and clean up
            subtopics = [line.strip("- •").strip() for line in subtopics_response.content.split("\n") if line.strip() and not line.startswith("[") and not line.startswith("]")]

        return subtopics[:8]  # Limit to 8 subtopics
    
    async def _generate_content_llm(self, subject: str, grade: str, chapter: str, topic: str, subtopic: str, content_type: str, prep_level: str) -> str:
        """Generate content for a single subtopic using LLM"""
        content_prompt = f"""
        Generate educational content for:
        Subject: {subject}
        Grade: {grade}
        Chapter: {chapter}
        Topic: {topic}
        Subtopic: {subtopic}
        Content Type: {content_type}
        Preparation Level: {prep_level}

        Create comprehensive educational material that includes:
        1. Clear explanation of the concept
        2. Examples and illustrations
        3. Practice problems/questions
        4. Key points to remember

        Format as structured educational content.
        """

        content_response = await self.llm.ainvoke([
            SystemMessage(content=f"You are an expert {subject} teacher creating content for {grade} students at {prep_level} level."),
            HumanMessage(content=content_prompt)
        ])

        return content_response.content
    
    async def _generate_all_content_llm(self, subject: str, grade: str, chapter: str, topic: str, subtopics: List[str], content_type: str, prep_level: str) -> List[Dict[str, Any]]:
        """Generate content for all subtopics using LLM"""
        generated_content = []
        for i, subtopic in enumerate(subtopics[:5], 1):  # Limit to 5 subtopics
            self.logger.info(f"Step 2.{i}: Generating content for subtopic: {subtopic}")
            
            content = await self._generate_content_llm(subject, grade, chapter, topic, subtopic, content_type, prep_level)
            
            generated_content.append({
                "subtopic": subtopic,
                "content": content,
                "section_number": i
            })
        
        return generated_content
    
    async def _generate_latex_llm(self, subject: str, grade: str, chapter: str, topic: str, generated_content: List[Dict[str, Any]], content_type: str = "Notes") -> str:
        """Generate LaTeX content using LLM with proper template"""
        try:
            # Try to use LaTeX service if available
            from app.services.latex_service import LaTeXService
            latex_service = LaTeXService()
            
            # Prepare content data for LaTeX generation
            content_data = {
                "subject": subject,
                "grade": grade,
                "chapter": chapter,
                "topic": topic,
                "content_type": content_type,
                "sections": generated_content,
                "subtopics": [item.get("subtopic", "") for item in generated_content]
            }
            
            result = await latex_service.generate_latex(content_data)
            return result.get("latex_content", "")
        except Exception as e:
            self.logger.warning(f"LaTeX service unavailable, using LLM fallback: {e}")
            
            # Fallback to LLM generation
            latex_prompt = f"""
            Convert the following educational content into LaTeX format suitable for {content_type.lower()}.

            Subject: {subject}
            Grade: {grade}
            Chapter: {chapter}
            Topic: {topic}
            Content Type: {content_type}

            Content sections:
            {chr(10).join([f"{i+1}. {item.get('subtopic', '')}: {item.get('content', '')[:200]}..." for i, item in enumerate(generated_content)])}

            Create a well-formatted LaTeX document using the {content_type.lower()} template.
            Use \\documentclass{{{content_type.lower()}}} and include proper sections, subsections, and formatting.
            Return ONLY the LaTeX code without any introduction or explanation text.
            """

            latex_response = await self.llm.ainvoke([
                SystemMessage(content="You are a LaTeX expert creating educational materials. Return only LaTeX code without any introduction or explanation text."),
                HumanMessage(content=latex_prompt)
            ])

            return latex_response.content
    
    async def _generate_validation_llm(self, subject: str, grade: str, topic: str, content_type: str, generated_content: List[Dict[str, Any]]) -> str:
        """Generate validation feedback using LLM"""
        validation_prompt = f"""
        Evaluate the following educational content for quality and appropriateness:

        Subject: {subject}
        Grade: {grade}
        Topic: {topic}
        Content Type: {content_type}

        Content covers {len(generated_content)} subtopics.

        Provide a quality assessment on:
        1. Age-appropriateness for {grade}
        2. Content accuracy and completeness
        3. Clarity and engagement level
        4. Educational value
        5. Areas for improvement

        Give a score out of 10 and detailed feedback.
        """

        validation_response = await self.llm.ainvoke([
            SystemMessage(content="You are an expert educational content validator and curriculum specialist."),
            HumanMessage(content=validation_prompt)
        ])

        return validation_response.content
    
    async def _finalize_workflow_node(self, state: AgentState) -> AgentState:
        """Finalize workflow and prepare results"""
        try:
            workflow_id = state.metadata.get("workflow_id", "unknown")
            start_time = state.metadata.get("start_time", 0)
            end_time = asyncio.get_event_loop().time()
            execution_time = end_time - start_time
            
            coordination_result = state.metadata.get("coordination_result", {})
            
            final_result = {
                "agent": self.agent_id,
                "workflow_id": workflow_id,
                "status": "completed",
                "execution_time": execution_time,
                "result": coordination_result
            }
            
            # Update workflow tracking
            if workflow_id in self.active_workflows:
                self.active_workflows[workflow_id]["status"] = "completed"
                self.active_workflows[workflow_id]["end_time"] = end_time
                self.active_workflows[workflow_id]["execution_time"] = execution_time
            
            state.result = final_result
            
            self.logger.info(
                f"Workflow {workflow_id} completed in {execution_time:.2f}s"
            )
            
        except Exception as e:
            state.error = f"Finalization error: {e}"
            self.logger.error(state.error)
        
        return state
    
    async def stop(self):
        """Stop the agent and cleanup resources"""
        await super().stop()
        if self.a2a_client:
            await self.a2a_client.close()
    
    async def process_task(
        self,
        task: Dict[str, Any],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Process orchestration task"""
        # Workflow handles the actual processing
        return {"status": "processed_by_workflow"}
    
    def get_workflow_status(self, workflow_id: str) -> Dict[str, Any]:
        """Get status of a specific workflow"""
        if workflow_id in self.active_workflows:
            return self.active_workflows[workflow_id]
        return {"status": "not_found", "workflow_id": workflow_id}
    
    def get_all_workflows(self) -> Dict[str, Any]:
        """Get all workflow statuses"""
        return {
            "total_workflows": len(self.active_workflows),
            "workflows": self.active_workflows
        }

    async def process_content_generation_request(self, request: Dict[str, Any]) -> Dict[str, Any]:
        """Process a content generation request from the UI"""
        try:
            self.logger.info(f"Processing content generation request: {request}")

            # Create initial state
            initial_state = AgentState(
                current_task=request,
                metadata={"source": "ui"}
            )

            # Execute workflow
            result = await self.workflow.ainvoke(initial_state)

            # Handle workflow result
            if hasattr(result, 'error') and result.error:
                self.logger.error(f"Error in content generation workflow: {result.error}")
                return {
                    "status": "error",
                    "error": result.error,
                    "workflow_id": result.metadata.get("workflow_id", "unknown")
                }

            # Extract coordination result
            metadata = getattr(result, 'metadata', {})
            coordination_result = metadata.get("coordination_result", {})
            
            # Log what we got
            self.logger.info(f"Coordination result keys: {list(coordination_result.keys())}")
            self.logger.info(f"Subtopics: {len(coordination_result.get('subtopics', []))}")
            self.logger.info(f"Generated sections: {len(coordination_result.get('generated_sections', []))}")
            self.logger.info(f"LaTeX length: {len(coordination_result.get('latex_content', ''))}")

            # Build comprehensive content from generated sections
            generated_sections = coordination_result.get("generated_sections", [])
            subtopics = coordination_result.get("subtopics", [])

            # Create main content
            main_content_parts = [
                f"# {coordination_result.get('subject', 'Educational Content')}",
                f"## {coordination_result.get('grade', 'Grade Unknown')} - {coordination_result.get('chapter', 'Chapter Unknown')}",
                f"### Topic: {coordination_result.get('topic', 'Topic Unknown')}",
                "",
                f"**Content Type:** {request.get('content_type', 'Notes')}",
                f"**Preparation Level:** {request.get('prep_level', 'Intermediate')}",
                f"**Generated Sections:** {len(generated_sections)}",
                ""
            ]

            # Add agent usage information
            agent_usage = coordination_result.get("agent_usage", {})
            if agent_usage:
                main_content_parts.extend([
                    "## Agent Usage",
                    f"- **Agents Used:** {', '.join(agent_usage.get('agents_used', []))}",
                    f"- **Available:** {agent_usage.get('available_agents', 0)}/{agent_usage.get('total_agents', 0)}",
                    f"- **Fallback Steps:** {', '.join(agent_usage.get('fallback_steps', []))}",
                    ""
                ])

            # Add table of contents
            main_content_parts.append("## Table of Contents")
            for i, section in enumerate(generated_sections, 1):
                main_content_parts.append(f"{i}. {section['subtopic']}")

            main_content_parts.extend(["", "---", ""])

            # Add each section's content
            for section in generated_sections:
                main_content_parts.extend([
                    f"## Section {section['section_number']}: {section['subtopic']}",
                    "",
                    section['content'],
                    "",
                    "---",
                    ""
                ])

            ui_response = {
                "status": "completed",
                "workflow_id": metadata.get("workflow_id", "unknown"),
                "execution_time": metadata.get("execution_time", 0),
                "subject": coordination_result.get("subject", request.get("subject", "Unknown")),
                "grade": coordination_result.get("grade", request.get("grade", "Unknown")),
                "chapter": coordination_result.get("chapter", request.get("chapter", "Unknown")),
                "topic": coordination_result.get("topic", request.get("topic", "Unknown")),
                "subtopics_generated": subtopics,
                "generated_content": "\n".join(main_content_parts),
                "latex_content": coordination_result.get("latex_content", "LaTeX content will be generated here"),
                "validation_score": coordination_result.get("validation_feedback", "Validation feedback will appear here"),
                "agent_usage": agent_usage
            }

            return ui_response

        except Exception as e:
            self.logger.error(f"Error in process_content_generation_request: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "workflow_id": "unknown"
            }


# Main entry point for running the agent standalone
if __name__ == "__main__":
    import asyncio
    
    async def main():
        agent = ClientAgent()
        await agent.start()
        
        print(f"Client Agent started on port {agent.port}")
        print("Press Ctrl+C to stop...")
        
        try:
            while agent.is_running:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\nStopping agent...")
            await agent.stop()
    
    asyncio.run(main())
