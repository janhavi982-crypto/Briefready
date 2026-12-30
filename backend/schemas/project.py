
from pydantic import BaseModel
from typing import Optional


class ProjectCreate(BaseModel):
    project_name: Optional[str] = None
    client_request: str


class ProjectResponse(BaseModel):
    id: int
    project_name: Optional[str]
    client_request: str
    status: str

    class Config:
        from_attributes = True
