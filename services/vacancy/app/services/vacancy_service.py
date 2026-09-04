from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.vacancy import Vacancy, RequiredSkill, Application, VacancyStatus, ApplicationStatus
from app.repositories.vacancy_repository import VacancyRepository
from app.schemas.vacancy import VacancyCreate, VacancyUpdate


def _norm(names: list[str]) -> list[str]:
    return [n.strip().lower() for n in names if n.strip()]


class VacancyService:
    def __init__(self, db: Session):
        self.repo = VacancyRepository(db)

    def create(self, user: dict, data: VacancyCreate) -> Vacancy:
        vacancy = Vacancy(
            recruiter_id=user["id"], title=data.title, description=data.description,
            company=data.company, salary_min=data.salary_min, salary_max=data.salary_max,
            city=data.city, status=data.status,
        )
        vacancy.required_skills = [RequiredSkill(skill_name=n) for n in _norm(data.required_skills)]
        return self.repo.add(vacancy)

    def get(self, vacancy_id: int, user: dict) -> Vacancy:
        vacancy = self.repo.get(vacancy_id)
        if vacancy is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Vacancy not found")
        is_owner = vacancy.recruiter_id == user["id"]
        if vacancy.status != VacancyStatus.active and not is_owner and user["role"] != "admin":
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Vacancy not found")
        return vacancy

    def search(self, user: dict, skills: str | None, city: str | None, salary_min: float | None,
               mine: bool) -> list[Vacancy]:
        names = _norm(skills.split(",")) if skills else None
        if mine and user["role"] == "recruiter":
            return self.repo.search(names, city, salary_min, recruiter_id=user["id"])
        return self.repo.search(names, city, salary_min, include_all=user["role"] == "admin")

    def _owner_or_admin(self, vacancy: Vacancy, user: dict) -> None:
        if vacancy.recruiter_id != user["id"] and user["role"] != "admin":
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Only owner can manage vacancy")

    def update(self, vacancy_id: int, user: dict, data: VacancyUpdate) -> Vacancy:
        vacancy = self.get(vacancy_id, user)
        if vacancy.recruiter_id != user["id"]:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Only owner can edit vacancy")
        payload = data.model_dump(exclude_none=True)
        skills = payload.pop("required_skills", None)
        for field, value in payload.items():
            setattr(vacancy, field, value)
        if skills is not None:
            vacancy.required_skills = [RequiredSkill(skill_name=n) for n in _norm(skills)]
        return self.repo.save(vacancy)

    def delete(self, vacancy_id: int, user: dict) -> None:
        vacancy = self.get(vacancy_id, user)
        self._owner_or_admin(vacancy, user)
        self.repo.delete(vacancy)

    def apply(self, vacancy_id: int, user: dict, resume_id: int) -> Application:
        vacancy = self.get(vacancy_id, user)
        if vacancy.status != VacancyStatus.active:
            raise HTTPException(status.HTTP_409_CONFLICT, "Vacancy is not active")
        if self.repo.find_application(vacancy_id, user["id"]):
            raise HTTPException(status.HTTP_409_CONFLICT, "Already applied")
        return self.repo.add_application(Application(
            vacancy_id=vacancy_id, candidate_id=user["id"], resume_id=resume_id,
        ))

    def applications(self, vacancy_id: int, user: dict) -> list[Application]:
        vacancy = self.get(vacancy_id, user)
        self._owner_or_admin(vacancy, user)
        return self.repo.applications_for_vacancy(vacancy_id)

    def my_applications(self, user: dict) -> list[Application]:
        return self.repo.applications_for_candidate(user["id"])

    def set_status(self, application_id: int, user: dict, new_status: ApplicationStatus) -> Application:
        application = self.repo.get_application(application_id)
        if application is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Application not found")
        vacancy = self.repo.get(application.vacancy_id)
        self._owner_or_admin(vacancy, user)
        application.status = new_status
        return self.repo.save(application)
