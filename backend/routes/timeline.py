
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Project

router = APIRouter(
    prefix="/estimate-timeline",
    tags=["Timeline Estimation"]
)

TASK_DURATIONS = {
    "ui_ux_design": 5,
    "frontend": 10,
    "backend": 8,
    "database": 3,
    "payment_integration": 3,
    "testing": 4,
    "deployment": 2
}


class TimelineRequest(BaseModel):
    project_id: int
    features: List[str] = Field(min_length=1)


@router.post("/")
def estimate_timeline(
    data: TimelineRequest,
    db: Session = Depends(get_db)
):
    project = db.query(Project).filter(
        Project.id == data.project_id
    ).first()

    if not project:
        raise HTTPException(
            status_code=404,
            detail="Project not found"
        )

    milestones = []
    total_days = 0

    for feature in data.features:
        if feature not in TASK_DURATIONS:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown feature: {feature}"
            )

        duration = TASK_DURATIONS[feature]

        milestones.append({
            "task": feature,
            "duration_days": duration,
            "start_day": total_days + 1,
            "end_day": total_days + duration
        })

        total_days += duration

    # Save estimated timeline in database
    project.timeline = f"{total_days} working days"

    db.commit()
    db.refresh(project)

    return {
        "message": "Timeline estimated and saved successfully",
        "project_id": project.id,
        "total_estimated_days": total_days,
        "timeline": project.timeline,
        "milestones": milestones,
        "note": "Sequential working-day estimate. Client approval delays are excluded."
    }
