
from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.sql import func
from .database import Base


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    project_name = Column(String(200), nullable=True)
    client_request = Column(Text, nullable=False)

    project_brief = Column(Text, nullable=True)
    proposal = Column(Text, nullable=True)

    budget = Column(Integer, nullable=True)
    timeline = Column(String(100), nullable=True)

    status = Column(String(50), default="created")

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )
