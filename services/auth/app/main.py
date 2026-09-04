from fastapi import FastAPI
from app.config import settings
from app.database import Base, engine, SessionLocal
from app.routers import auth_router
from app.services.auth_service import AuthService

Base.metadata.create_all(bind=engine)


def ensure_admin() -> None:
    with SessionLocal() as db:
        AuthService(db).ensure_admin(settings.admin_email, settings.admin_password)


ensure_admin()

app = FastAPI(
    title="Auth Service", version="1.0.0",
    docs_url="/api/auth/docs",
    openapi_url="/api/auth/openapi.json",
)
app.include_router(
    auth_router.router, prefix="/api/auth", tags=["auth"]
)
