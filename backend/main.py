
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from database.database import Base, engine
from database import models
from routes.analyze import router as project_router
from routes.budget import router as budget_router
from routes.timeline import router as timeline_router
from routes.brief import router as brief_router
from routes.proposal import router as proposal_router
from routes.export import router as export_router
app = FastAPI(
    title="BriefReady API",
    description="AI-Powered Freelancer Assistant",
    version="1.0.0"
)
app.include_router(project_router)
app.include_router(budget_router)
app.include_router(timeline_router)
app.include_router(brief_router)
app.include_router(proposal_router)
app.include_router(export_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


@app.get("/")
def home():
    return {
        "message": "Welcome to BriefReady API",
        "status": "Running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "database": "connected"
    }
