
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import get_db
from database.models import Project
from schemas.project import ProjectCreate

router = APIRouter(
    prefix="/projects",
    tags=["Projects"]
)


@router.post("/create")
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db)
):
    client_request = data.client_request.strip()

    if not client_request:
        raise HTTPException(
            status_code=400,
            detail="Client request cannot be empty"
        )

    project_name = data.project_name

    if project_name is not None:
        project_name = project_name.strip()

        if not project_name:
            raise HTTPException(
                status_code=400,
                detail="Project name cannot be empty"
            )

    project = Project(
        project_name=project_name,
        client_request=client_request
    )

    db.add(project)
    db.commit()
    db.refresh(project)

    return {
        "message": "Project created successfully",
        "project_id": project.id,
        "project_name": project.project_name,
        "status": project.status
    }


@router.get("/")
def get_projects(db: Session = Depends(get_db)):
    projects = db.query(Project).order_by(
        Project.id.desc()
    ).all()

    return projects


@router.get("/{project_id}")
def get_project(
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

    return project
