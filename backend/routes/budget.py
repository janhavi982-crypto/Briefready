
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, Field
from typing import List
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Project

router = APIRouter(
    prefix="/estimate-budget",
    tags=["Budget Estimation"]
)

TASK_RATES = {
    "ui_ux_design": 8000,
    "frontend": 15000,
    "backend": 12000,
    "database": 5000,
    "payment_integration": 5000,
    "testing": 3000,
    "deployment": 2000
}


class BudgetRequest(BaseModel):
    project_id: int
    features: List[str] = Field(min_length=1)
    complexity: str = "medium"


@router.post("/")
def estimate_budget(
    data: BudgetRequest,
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

    complexity_multiplier = {
        "low": 0.8,
        "medium": 1.0,
        "high": 1.5
    }

    complexity = data.complexity.lower()

    if complexity not in complexity_multiplier:
        raise HTTPException(
            status_code=400,
            detail="Complexity must be low, medium or high"
        )

    breakdown = {}
    total = 0

    for feature in data.features:
        if feature not in TASK_RATES:
            raise HTTPException(
                status_code=400,
                detail=f"Unknown feature: {feature}"
            )

        adjusted_cost = round(
            TASK_RATES[feature] *
            complexity_multiplier[complexity]
        )

        breakdown[feature] = adjusted_cost
        total += adjusted_cost

    # Save estimated budget in database
    project.budget = total

    db.commit()
    db.refresh(project)

    return {
        "message": "Budget estimated and saved successfully",
        "project_id": project.id,
        "currency": "INR",
        "complexity": complexity,
        "breakdown": breakdown,
        "total_estimated_budget": total,
        "note": "Illustrative estimate, not a market quotation."
    }
