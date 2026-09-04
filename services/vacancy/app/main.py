from fastapi import FastAPI
from app.database import Base, engine
from app.routers import vacancy_router, application_router

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Vacancy Service", version="1.0.0",
    docs_url="/api/vacancies/docs",
    openapi_url="/api/vacancies/openapi.json",
)
app.include_router(
    vacancy_router.router, prefix="/api/vacancies", tags=["vacancies"]
)
app.include_router(
    application_router.router, prefix="/api/applications", tags=["applications"]
)
