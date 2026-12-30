from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database.database import get_db
from database.models import Project
from services.ai_service import generate_ai_response

router = APIRouter(
    prefix="/generate-brief",
    tags=["Project Brief"]
)


class BriefRequest(BaseModel):
    project_id: int


@router.post("/")
def generate_brief(
    data: BriefRequest,
    db: Session = Depends(get_db)
):
    # Find project
    project = db.query(Project).filter(
        Project.id == data.project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # Prepare AI prompt
    prompt = f"""
    You are BriefReady, an expert AI assistant
    helping freelancers understand client requirements.

    Generate a professional and detailed project brief
    based on the client's request.

    PROJECT NAME:
    {project.project_name or "Not specified"}

    CLIENT REQUEST:
    {project.client_request}

    Your project brief must contain:

    1. Project Overview
    2. Project Objectives
    3. Key Features and Functionalities
    4. Technical Requirements
    5. Expected Deliverables
    6. Important Assumptions or Missing Information

    Instructions:
    - Use professional and clear language.
    - Organize the brief with proper headings.
    - Do not invent requirements that the client
      has not mentioned.
    - Clearly mention assumptions where information
      is missing.
    - Make the brief useful for a freelancer.
    """

    # Generate brief using Gemini
    try:
        generated_brief = generate_ai_response(prompt)

    except RuntimeError as e:
        raise e
        # raise HTTPException(
        #     status_code=502,
        #     detail="AI service is currently unavailable. Please try again."
        # )

    if not generated_brief:
        raise HTTPException(
            status_code=502,
            detail="AI could not generate the project brief."
        )

    # Save generated brief
    project.project_brief = generated_brief
    project.status = "brief_generated"

    db.commit()
    db.refresh(project)

    return {
        "message": "AI-generated project brief saved successfully",
        "project_id": project.id,
        "status": project.status,
        "project_brief": project.project_brief
    }