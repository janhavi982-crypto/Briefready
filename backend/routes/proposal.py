
from datetime import datetime, timezone, timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Project
from services.ai_service import generate_ai_response


router = APIRouter(
    prefix="/generate-proposal",
    tags=["Proposal"]
)


@router.post("/")
def generate_proposal(
    project_id: int,
    db: Session = Depends(get_db)
):
    # Find project
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    # Brief must exist before proposal generation
    if not project.project_brief:
        raise HTTPException(
            status_code=400,
            detail="Generate the project brief before creating a proposal."
        )

    # Get current Indian date (IST)
    india_timezone = timezone(
        timedelta(hours=5, minutes=30)
    )

    proposal_date = datetime.now(
        india_timezone
    ).strftime("%B %d, %Y")

    # Prepare AI prompt
    prompt = f"""
You are BriefReady, an expert freelance business consultant.

Create a professional client-facing project proposal
based on the following project information.

PROJECT NAME:
{project.project_name or "Not specified"}

PROPOSAL DATE:
{proposal_date}

CLIENT REQUEST:
{project.client_request}

PROJECT BRIEF:
{project.project_brief}

ESTIMATED BUDGET:
{"INR " + format(project.budget, ",") if project.budget is not None else "Not estimated yet"}

ESTIMATED TIMELINE:
{project.timeline or "Not estimated yet"}

Structure the proposal using these sections:

1. Proposal Introduction
2. Understanding of Client Requirements
3. Proposed Solution
4. Scope of Work
5. Project Deliverables
6. Estimated Budget
7. Project Timeline
8. Terms and Conditions
9. Conclusion

Instructions:
- Maintain a professional and persuasive tone.
- Make the proposal specific to this project.
- Use the supplied budget and timeline exactly.
- Use the exact proposal date provided above.
- Do not generate any fictional or outdated date.
- Do not invent client commitments, guarantees,
  payment terms or technical requirements.
- Clearly label suggested terms as proposals
  requiring client approval.
- If budget or timeline is unavailable, mention
  that it is yet to be finalized.
"""

    # Generate proposal using Gemini
    try:
        generated_proposal = generate_ai_response(prompt)

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail="AI service is currently unavailable. Please try again."
        ) from error

    if not generated_proposal:
        raise HTTPException(
            status_code=502,
            detail="AI could not generate the proposal."
        )

    # Save proposal
    project.proposal = generated_proposal
    project.status = "proposal_generated"

    try:
        db.commit()
        db.refresh(project)

    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save the generated proposal."
        ) from error

    return {
        "message": "AI-generated proposal saved successfully",
        "project_id": project.id,
        "status": project.status,
        "proposal": project.proposal
    }


@router.get("/{project_id}")
def get_proposal(
    project_id: int,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    return {
        "project_id": project.id,
        "proposal": project.proposal
    }
