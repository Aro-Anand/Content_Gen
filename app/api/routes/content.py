"""
Content generation endpoints
"""

from typing import Dict, Any
from fastapi import APIRouter, HTTPException, Request, BackgroundTasks, UploadFile, File
from fastapi.responses import JSONResponse, FileResponse
from datetime import datetime
from pathlib import Path

from app.models.content_models import (
    ContentRequest, 
    ContentResponse, 
    ContentError
)
from app.models.agent_models import WorkflowStatus
from app.core.exceptions import ContentGenerationError
from app.core.logging import get_logger

router = APIRouter()
logger = get_logger("content_api")


@router.post("/generate", response_model=ContentResponse)
async def generate_content(
    request: ContentRequest,
    app_request: Request,
    background_tasks: BackgroundTasks
):
    """
    Generate educational content
    
    This endpoint generates comprehensive educational content including:
    - Structured content sections
    - LaTeX formatted output  
    - Quality validation
    - Multiple content types (Notes, Material, Exercise, Examples)
    """
    
    content_service = getattr(app_request.app.state, 'content_service', None)
    
    if not content_service:
        raise HTTPException(
            status_code=503,
            detail="Content service not available"
        )
    
    try:
        logger.info(f"Content generation request: {request.dict()}")
        
        # Generate content
        result = await content_service.generate_content(request.dict())
        
        if result.get("status") == "error":
            raise ContentGenerationError(
                message=result.get("error", "Unknown error"),
                error_code="GENERATION_FAILED"
            )
        
        return result
        
    except ContentGenerationError:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in content generation: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/workflow/{workflow_id}/status", response_model=WorkflowStatus)
async def get_workflow_status(workflow_id: str, app_request: Request):
    """Get the status of a specific workflow"""
    
    content_service = getattr(app_request.app.state, 'content_service', None)
    
    if not content_service:
        raise HTTPException(
            status_code=503,
            detail="Content service not available"
        )
    
    try:
        status = await content_service.get_workflow_status(workflow_id)
        
        if not status:
            raise HTTPException(
                status_code=404,
                detail=f"Workflow {workflow_id} not found"
            )
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting workflow status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/workflows")
async def list_workflows(app_request: Request):
    """List all active workflows"""
    
    content_service = getattr(app_request.app.state, 'content_service', None)
    
    if not content_service:
        raise HTTPException(
            status_code=503,
            detail="Content service not available"
        )
    
    try:
        workflows = await content_service.list_workflows()
        return {
            "status": "success",
            "workflows": workflows,
            "total": len(workflows)
        }
        
    except Exception as e:
        logger.error(f"Error listing workflows: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/types")
async def get_content_types():
    """Get available content types and their descriptions"""
    return {
        "content_types": {
            "Notes": {
                "description": "Presentation slides and lecture notes",
                "class_file": "notes.cls",
                "suitable_for": ["lectures", "presentations", "study_notes"]
            },
            "Material": {
                "description": "Comprehensive educational materials and handouts",
                "class_file": "material.cls", 
                "suitable_for": ["textbooks", "study_guides", "reference_materials"]
            },
            "Exercise": {
                "description": "Problem sets and practice exercises",
                "class_file": "exercise.cls",
                "suitable_for": ["homework", "practice_sets", "assessments"]
            },
            "Examples": {
                "description": "Worked examples with step-by-step solutions",
                "class_file": "examples.cls",
                "suitable_for": ["tutorials", "worked_solutions", "demonstrations"]
            }
        },
        "preparation_levels": ["Basic", "Intermediate", "Advanced"],
        "supported_subjects": [
            "Mathematics",
            "Physics", 
            "Chemistry",
            "Biology",
            "Computer Science",
            "English",
            "History"
        ]
    }


@router.post("/latex/download")
async def download_latex(
    content_data: Dict[str, Any],
    app_request: Request
):
    """Generate and download LaTeX file"""
    
    content_service = getattr(app_request.app.state, 'content_service', None)
    
    if not content_service:
        raise HTTPException(
            status_code=503,
            detail="Content service not available"
        )
    
    try:
        # Generate LaTeX content
        latex_result = await content_service.generate_latex_only(content_data)
        
        if not latex_result.get("output_path"):
            raise ContentGenerationError(
                message="Failed to generate LaTeX file",
                error_code="LATEX_GENERATION_FAILED"
            )
        
        # Return file for download
        return FileResponse(
            path=latex_result["output_path"],
            filename=latex_result["filename"],
            media_type="application/x-tex"
        )
        
    except ContentGenerationError:
        raise
    except Exception as e:
        logger.error(f"Error generating LaTeX download: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Internal server error: {str(e)}"
        )


@router.get("/templates")
async def get_latex_templates():
    """Get information about available LaTeX templates"""
    return {
        "templates": {
            "notes.cls": {
                "name": "Educational Notes",
                "description": "Beamer-based presentation template",
                "features": ["slides", "sections", "Q&A_pages", "themes"],
                "base_class": "beamer"
            },
            "material.cls": {
                "name": "Educational Material", 
                "description": "Article-based material template",
                "features": ["definitions", "examples", "notes", "warnings"],
                "base_class": "article"
            },
            "exercise.cls": {
                "name": "Exercise Sets",
                "description": "Problem and exercise template",
                "features": ["problems", "solutions", "hints", "scoring"],
                "base_class": "article"
            },
            "examples.cls": {
                "name": "Worked Examples",
                "description": "Step-by-step example template", 
                "features": ["examples", "steps", "results", "explanations"],
                "base_class": "article"
            }
        },
        "location": "templates/latex/cls/",
        "usage": "Use content_type parameter to select template"
    }


@router.post("/upload")
async def upload_resource(
    file: UploadFile = File(...),
    app_request: Request = None
):
    """Upload educational resource files"""
    try:
        logger.info(f"Uploading file: {file.filename}")
        
        # Validate file type
        allowed_extensions = {'.pdf', '.docx', '.txt', '.md'}
        file_extension = Path(file.filename).suffix.lower()
        
        if file_extension not in allowed_extensions:
            raise HTTPException(
                status_code=400, 
                detail=f"File type {file_extension} not supported. Allowed types: {', '.join(allowed_extensions)}"
            )
        
        # Validate file size (max 10MB)
        max_size = 10 * 1024 * 1024  # 10MB
        file_content = await file.read()
        if len(file_content) > max_size:
            raise HTTPException(
                status_code=400,
                detail=f"File size too large. Maximum size: 10MB"
            )
        
        # Create uploads directory if it doesn't exist
        upload_dir = Path("uploads")
        upload_dir.mkdir(exist_ok=True)
        
        # Save file with timestamp to avoid conflicts
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        safe_filename = f"{timestamp}_{file.filename}"
        file_path = upload_dir / safe_filename
        
        with open(file_path, "wb") as f:
            f.write(file_content)
        
        # Process file content based on type
        processed_content = ""
        if file_extension in ['.txt', '.md']:
            processed_content = file_content.decode('utf-8')[:1000]  # First 1000 chars
        
        logger.info(f"File uploaded successfully: {safe_filename}")
        
        return {
            "status": "success",
            "message": "File uploaded successfully",
            "filename": safe_filename,
            "original_filename": file.filename,
            "file_size": len(file_content),
            "file_type": file_extension,
            "upload_path": str(file_path),
            "preview": processed_content if processed_content else "Preview not available for this file type",
            "upload_time": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"File upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@router.get("/uploads")
async def list_uploads():
    """List all uploaded files"""
    try:
        upload_dir = Path("uploads")
        if not upload_dir.exists():
            return {"uploads": []}
        
        files = []
        for file_path in upload_dir.iterdir():
            if file_path.is_file():
                stat = file_path.stat()
                files.append({
                    "filename": file_path.name,
                    "size": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                    "extension": file_path.suffix
                })
        
        return {"uploads": files}
        
    except Exception as e:
        logger.error(f"List uploads error: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to list uploads: {str(e)}")


@router.delete("/uploads/{filename}")
async def delete_upload(filename: str):
    """Delete an uploaded file"""
    try:
        upload_dir = Path("uploads")
        file_path = upload_dir / filename
        
        if not file_path.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        file_path.unlink()
        logger.info(f"File deleted: {filename}")
        
        return {"status": "success", "message": f"File {filename} deleted successfully"}
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete upload error: {e}")
        raise HTTPException(status_code=500, detail=f"Delete failed: {str(e)}")
