from fastapi import FastAPI
from app.database import Base, engine
from app.routers import resume_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Resume Service", version="1.0.0",
    docs_url="/api/resumes/docs",
    openapi_url="/api/resumes/openapi.json",
)
app.include_router(
    resume_router.router, prefix="/api/resumes", tags=["resumes"]
)
