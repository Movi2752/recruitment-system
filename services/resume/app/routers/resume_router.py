from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from app.models.resume import Resume, Skill
from app.schemas.resume import ResumeCreate, ResumeUpdate, ResumeResponse
from app.services.resume_service import ResumeService
from app.dependencies import get_db, get_current_user, require_role

router = APIRouter()


@router.post("/", response_model=ResumeResponse, status_code=201)
def create_resume(
    data: ResumeCreate,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("candidate")),
):
    return ResumeService(db).create(user, data)


@router.get("/", response_model=list[ResumeResponse])
def search_resumes(
    skills: str | None = Query(None, description="Навыки через запятую"),
    city: str | None = None,
    min_experience: int | None = None,
    salary_max: float | None = None,
    db: Session = Depends(get_db),
    user: dict = Depends(require_role("recruiter", "admin")),
):
    query = db.query(Resume)
    if city:
        query = query.filter(Resume.city == city)
    if min_experience is not None:
        query = query.filter(Resume.experience_years >= min_experience)
    if salary_max is not None:
        query = query.filter(Resume.salary_expectation <= salary_max)
    if skills:
        names = [s.strip().lower() for s in skills.split(",")]
        query = query.join(Resume.skills).filter(Skill.name.in_(names))
    return query.distinct().all()


@router.get("/my", response_model=list[ResumeResponse])
def my_resumes(db: Session = Depends(get_db), user: dict = Depends(require_role("candidate"))):
    return ResumeService(db).my_resumes(user)


@router.get("/{resume_id}", response_model=ResumeResponse)
def get_resume(resume_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    return ResumeService(db).get(resume_id, user)


@router.put("/{resume_id}", response_model=ResumeResponse)
def update_resume(resume_id: int, data: ResumeUpdate,
                  db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    return ResumeService(db).update(resume_id, user, data)


@router.delete("/{resume_id}", status_code=204)
def delete_resume(resume_id: int, db: Session = Depends(get_db), user: dict = Depends(get_current_user)):
    ResumeService(db).delete(resume_id, user)
