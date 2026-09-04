from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.schemas.vacancy import ApplicationStatusUpdate, ApplicationResponse
from app.services.vacancy_service import VacancyService
from app.dependencies import get_db, require_role

router = APIRouter()


@router.get("/my", response_model=list[ApplicationResponse])
def my_applications(db: Session = Depends(get_db), user: dict = Depends(require_role("candidate"))):
    return VacancyService(db).my_applications(user)


@router.put("/{application_id}/status", response_model=ApplicationResponse)
def set_status(application_id: int, data: ApplicationStatusUpdate, db: Session = Depends(get_db),
               user: dict = Depends(require_role("recruiter", "admin"))):
    return VacancyService(db).set_status(application_id, user, data.status)
