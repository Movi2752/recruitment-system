from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.schemas.vacancy import (
    VacancyCreate, VacancyUpdate, VacancyResponse, ApplicationCreate, ApplicationResponse
)
from app.services.vacancy_service import VacancyService
from app.dependencies import get_db, get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=VacancyResponse, status_code=201)
def create_vacancy(data: VacancyCreate, db: Session = Depends(get_db),
                   user: dict = Depends(require_role("recruiter"))):
    return VacancyService(db).create(user, data)


@router.get("/", response_model=list[VacancyResponse])
def search_vacancies(
    skills: str | None = Query(None, description="Навыки через запятую"),
    city: str | None = None,
    salary_min: float | None = None,
    mine: bool = Query(False, description="Только вакансии текущего рекрутера"),
    db: Session = Depends(get_db),
    user: dict = Depends(get_current_user),
):
    return VacancyService(db).search(user, skills, city, salary_min, mine)


@router.get("/{vacancy_id}", response_model=VacancyResponse)
def get_vacancy(vacancy_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    return VacancyService(db).get(vacancy_id, user)


@router.put("/{vacancy_id}", response_model=VacancyResponse)
def update_vacancy(vacancy_id: int, data: VacancyUpdate, db: Session = Depends(get_db),
                   user: dict = Depends(require_role("recruiter"))):
    return VacancyService(db).update(vacancy_id, user, data)


@router.delete("/{vacancy_id}", status_code=204)
def delete_vacancy(vacancy_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    VacancyService(db).delete(vacancy_id, user)


@router.post("/{vacancy_id}/apply", response_model=ApplicationResponse, status_code=201)
def apply(vacancy_id: int, data: ApplicationCreate, db: Session = Depends(get_db),
          user: dict = Depends(require_role("candidate"))):
    return VacancyService(db).apply(vacancy_id, user, data.resume_id)


@router.get("/{vacancy_id}/applications", response_model=list[ApplicationResponse])
def applications(vacancy_id: int, db: Session = Depends(get_db),
                 user: dict = Depends(require_role("recruiter", "admin"))):
    return VacancyService(db).applications(vacancy_id, user)
