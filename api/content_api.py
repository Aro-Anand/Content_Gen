"""
Content Generation API - REST endpoints for frontend integration
"""
import os
import json
import asyncio
from typing import Dict, Any, List, Optional
from pathlib import Path
from datetime import datetime
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import JSONResponse, FileResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# Import our agents
import sys
sys.path.append(str(Path(__file__).parent.parent))

from src.agents.client_agent.agent_executor import ClientAgent
from src.core.logging_config import get_technical_logger, get_communication_logger
from database.vector_store import vector_store

# Global state
agents_started = False

# Lifespan event handler
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Handle application startup and shutdown events"""
    global agents_started

    # Initialize logger for lifespan events
    lifespan_logger = get_technical_logger("content_api_lifespan")

    # Startup
    try:
        lifespan_logger.log_technical(
            'INFO',
            "Content API starting up",
            {
                'service': 'content_api',
                'port': 8000,
                'timestamp': datetime.now().isoformat()
            }
        )

        # Initialize agent here during lifespan startup
        await _initialize_agent_async()
        agents_started = True
        lifespan_logger.log_technical('INFO', "Content API startup completed successfully")

    except Exception as e:
        lifespan_logger.log_technical(
            'ERROR',
            f"Content API startup failed: {e}",
            {'error': str(e)}
        )
        raise

    yield

    # Shutdown (if needed)
    lifespan_logger.log_technical('INFO', "Content API shutting down")

# Initialize FastAPI app
app = FastAPI(
    title="Content Generation API",
    description="API for educational content generation system",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify allowed origins
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
client_agent = ClientAgent()
tech_logger = get_technical_logger("content_api")
comm_logger = get_communication_logger()

# Initialize agent during lifespan startup
async def _initialize_agent_async():
    """Initialize the agent during application startup"""
    try:
        tech_logger.log_technical('INFO', "Initializing agent during startup")
        await client_agent.start()

        # Initialize vector store if available
        try:
            await vector_store.initialize()
            tech_logger.log_technical('INFO', "Vector store initialized")
        except Exception as e:
            tech_logger.log_technical('WARNING', f"Vector store initialization failed: {e}")

        tech_logger.log_technical('INFO', "Agent initialization completed successfully")
    except Exception as e:
        tech_logger.log_technical('ERROR', f"Agent initialization failed: {e}")
        raise

# Note: Agent initialization moved to lifespan handler to avoid asyncio.run() conflicts

# Pydantic models for request/response
class ContentGenerationRequest(BaseModel):
    subject: str
    grade: str  # e.g., "grade_10", "grade_11", etc.
    chapter: str
    topic: str
    content_type: str = "Notes"  # Notes, Exercises, Slides, etc.
    prep_level: str = "Intermediate"  # Beginner, Intermediate, Advanced
    include_examples: bool = True
    include_exercises: bool = True
    use_reference: bool = True
    author: str = "Content Generation System"

class UploadResponse(BaseModel):
    filename: str
    file_size: int
    content_type: str
    upload_id: str
    status: str

class ContentGenerationResponse(BaseModel):
    status: str
    workflow_id: str
    execution_time: float
    subject: str
    grade: str
    chapter: str
    topic: str
    subtopics_generated: List[str]
    generated_content: str
    latex_content: str
    validation_score: str
    download_urls: Optional[Dict[str, str]] = None

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy" if agents_started else "starting",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "client_agent": agents_started,
            "vector_store": "available" if hasattr(vector_store, 'collection') else "unavailable"
        }
    }

# Agent card endpoint (A2A protocol)
@app.get("/.well-known/agent.json")
async def get_agent_card():
    """A2A protocol agent card endpoint"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Agent not ready")

    agent_card = {
        "agent": {
            "id": client_agent.agent_id,
            "name": client_agent.name,
            "description": client_agent.description,
            "version": "1.0.0",
            "protocol_version": "2.0"
        },
        "capabilities": list(client_agent.a2a_agent.capabilities.keys()) if client_agent.a2a_agent else [],
        "endpoints": {
            "base_url": f"http://localhost:{client_agent.port}",
            "health": f"http://localhost:{client_agent.port}/health",
            "capabilities": f"http://localhost:{client_agent.port}/capabilities"
        },
        "supported_protocols": ["A2A/2.0", "HTTP/1.1"],
        "metadata": {
            "provider": "Content Generation System",
            "framework": "LangGraph + FastAPI",
            "llm_provider": "OpenAI"
        }
    }

    tech_logger.log_technical(
        'INFO',
        "Agent card requested",
        {
            'endpoint': '/.well-known/agent.json',
            'agent_id': client_agent.agent_id,
            'capabilities_count': len(agent_card['capabilities'])
        }
    )

    return JSONResponse(content=agent_card)

# Content generation endpoint
@app.post("/api/content/generate", response_model=ContentGenerationResponse)
async def generate_content(request: ContentGenerationRequest, background_tasks: BackgroundTasks):
    """Generate educational content"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Content generation service not ready")

    try:
        tech_logger.log_technical(
            'INFO',
            "Content generation request received",
            {
                'subject': request.subject,
                'grade': request.grade,
                'chapter': request.chapter,
                'topic': request.topic,
                'content_type': request.content_type,
                'prep_level': request.prep_level
            }
        )

        # Convert request to dict for agent
        request_data = request.dict()

        # Call the agent
        result = await client_agent.process_content_generation_request(request_data)

        if result.get("status") == "error":
            raise HTTPException(status_code=500, detail=result.get("error", "Content generation failed"))

        # Log success
        tech_logger.log_technical(
            'INFO',
            "Content generation completed",
            {
                'workflow_id': result.get('workflow_id'),
                'execution_time': result.get('execution_time'),
                'sections_generated': len(result.get('subtopics_generated', []))
            }
        )

        # Add download URLs
        workflow_id = result.get('workflow_id')
        result['download_urls'] = {
            'markdown': f'/api/content/download/{workflow_id}/markdown',
            'latex': f'/api/content/download/{workflow_id}/latex',
            'json': f'/api/content/download/{workflow_id}/json'
        }

        return ContentGenerationResponse(**result)

    except Exception as e:
        tech_logger.log_technical(
            'ERROR',
            f"Content generation failed: {e}",
            {
                'subject': request.subject,
                'grade': request.grade,
                'error': str(e)
            }
        )
        raise HTTPException(status_code=500, detail=str(e))

# File upload endpoint
@app.post("/api/upload", response_model=UploadResponse)
async def upload_file(
    file: UploadFile = File(...),
    background_tasks: BackgroundTasks = BackgroundTasks()
):
    """Upload files for processing"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Upload service not ready")

    try:
        # Validate file
        allowed_extensions = ['.pdf', '.txt', '.docx', '.md', '.tex']
        file_extension = Path(file.filename).suffix.lower()

        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400,
                detail=f"File type not allowed. Allowed types: {', '.join(allowed_extensions)}"
            )

        # Create uploads directory
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)

        # Generate unique filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        upload_id = f"{timestamp}_{file.filename}"
        file_path = upload_dir / upload_id

        # Save file
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)

        # Process file in background (index in vector store)
        background_tasks.add_task(process_uploaded_file, file_path, upload_id, file.filename)

        tech_logger.log_technical(
            'INFO',
            "File uploaded successfully",
            {
                'filename': file.filename,
                'upload_id': upload_id,
                'file_size': len(content),
                'content_type': file.content_type
            }
        )

        return UploadResponse(
            filename=file.filename,
            file_size=len(content),
            content_type=file.content_type,
            upload_id=upload_id,
            status="uploaded"
        )

    except Exception as e:
        tech_logger.log_technical('ERROR', f"File upload failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Get workflow status
@app.get("/api/workflow/{workflow_id}")
async def get_workflow_status(workflow_id: str):
    """Get status of a workflow"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Service not ready")

    try:
        status = client_agent.get_workflow_status(workflow_id)
        return status
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# List all workflows
@app.get("/api/workflows")
async def list_workflows():
    """List all workflows"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Service not ready")

    try:
        workflows = client_agent.get_all_workflows()
        return workflows
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Download endpoints
@app.get("/api/content/download/{workflow_id}/{format}")
async def download_content(workflow_id: str, format: str):
    """Download generated content in various formats"""
    if not agents_started:
        raise HTTPException(status_code=503, detail="Service not ready")

    try:
        # Get workflow status to find the content
        workflow_status = client_agent.get_workflow_status(workflow_id)

        if workflow_status.get("status") == "not_found":
            raise HTTPException(status_code=404, detail="Workflow not found")

        # For now, return placeholder - in production this would retrieve from storage
        if format == "markdown":
            content = f"# Content for workflow {workflow_id}\n\nGenerated content would be here..."
            filename = f"{workflow_id}_content.md"
            media_type = "text/markdown"
        elif format == "latex":
            content = f"% LaTeX content for workflow {workflow_id}\n\\documentclass{{article}}\n\\begin{{document}}\nContent here...\n\\end{{document}}"
            filename = f"{workflow_id}_content.tex"
            media_type = "application/x-tex"
        elif format == "json":
            content = json.dumps({"workflow_id": workflow_id, "status": "placeholder"}, indent=2)
            filename = f"{workflow_id}_metadata.json"
            media_type = "application/json"
        else:
            raise HTTPException(status_code=400, detail="Invalid format")

        # Return file response
        from fastapi.responses import Response
        return Response(
            content=content,
            media_type=media_type,
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    except HTTPException:
        raise
    except Exception as e:
        tech_logger.log_technical('ERROR', f"Download failed: {e}")
        raise HTTPException(status_code=500, detail=str(e))

# Background task to process uploaded files
async def process_uploaded_file(file_path: Path, upload_id: str, original_filename: str):
    """Process uploaded file (index in vector store, extract text, etc.)"""
    try:
        tech_logger.log_technical(
            'INFO',
            "Processing uploaded file",
            {
                'upload_id': upload_id,
                'filename': original_filename,
                'file_path': str(file_path)
            }
        )

        # Here you would:
        # 1. Extract text from the file (PDF, DOCX, etc.)
        # 2. Split into chunks
        # 3. Index in vector store
        # 4. Store metadata

        # For now, just log that processing would happen
        tech_logger.log_technical(
            'INFO',
            "File processing completed (placeholder)",
            {'upload_id': upload_id}
        )

    except Exception as e:
        tech_logger.log_technical(
            'ERROR',
            f"File processing failed: {e}",
            {'upload_id': upload_id}
        )

# Get available subjects/chapters/topics (for UI dropdowns)
@app.get("/api/metadata/subjects")
async def get_subjects():
    """Get available subjects"""
    return {
        "subjects": [
            "Mathematics",
            "Science",
            "English",
            "History",
            "Geography",
            "Computer Science",
            "Physics",
            "Chemistry",
            "Biology"
        ]
    }

@app.get("/api/metadata/grades")
async def get_grades():
    """Get available grades"""
    return {
        "grades": [
            {"value": "grade_1", "label": "Grade 1"},
            {"value": "grade_2", "label": "Grade 2"},
            {"value": "grade_3", "label": "Grade 3"},
            {"value": "grade_4", "label": "Grade 4"},
            {"value": "grade_5", "label": "Grade 5"},
            {"value": "grade_6", "label": "Grade 6"},
            {"value": "grade_7", "label": "Grade 7"},
            {"value": "grade_8", "label": "Grade 8"},
            {"value": "grade_9", "label": "Grade 9"},
            {"value": "grade_10", "label": "Grade 10"},
            {"value": "grade_11", "label": "Grade 11"},
            {"value": "grade_12", "label": "Grade 12"}
        ]
    }

@app.get("/api/metadata/content-types")
async def get_content_types():
    """Get available content types"""
    return {
        "content_types": [
            {"value": "Notes", "label": "Lecture Notes"},
            {"value": "Exercises", "label": "Practice Exercises"},
            {"value": "Slides", "label": "Presentation Slides"},
            {"value": "Worksheet", "label": "Worksheets"},
            {"value": "Quiz", "label": "Quizzes/Tests"}
        ]
    }

@app.get("/api/metadata/prep-levels")
async def get_prep_levels():
    """Get available preparation levels"""
    return {
        "prep_levels": [
            {"value": "Beginner", "label": "Beginner"},
            {"value": "Intermediate", "label": "Intermediate"},
            {"value": "Advanced", "label": "Advanced"}
        ]
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
