from sqlalchemy.orm import Session
from app.models.vacancy import Vacancy, RequiredSkill, Application, VacancyStatus


class VacancyRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, vacancy_id: int) -> Vacancy | None:
        return self.db.get(Vacancy, vacancy_id)

    def search(self, skills: list[str] | None, city: str | None, salary_min: float | None,
               include_all: bool = False, recruiter_id: int | None = None) -> list[Vacancy]:
        query = self.db.query(Vacancy)
        if recruiter_id is not None:
            query = query.filter(Vacancy.recruiter_id == recruiter_id)
        elif not include_all:
            query = query.filter(Vacancy.status == VacancyStatus.active)
        if city:
            query = query.filter(Vacancy.city == city)
        if salary_min is not None:
            query = query.filter(Vacancy.salary_max >= salary_min)
        if skills:
            query = query.join(Vacancy.required_skills).filter(RequiredSkill.skill_name.in_(skills))
        return query.distinct().order_by(Vacancy.id.desc()).all()

    def add(self, vacancy: Vacancy) -> Vacancy:
        self.db.add(vacancy)
        self.db.commit()
        self.db.refresh(vacancy)
        return vacancy

    def save(self, obj) -> object:
        self.db.commit()
        self.db.refresh(obj)
        return obj

    def delete(self, vacancy: Vacancy) -> None:
        self.db.delete(vacancy)
        self.db.commit()

    def get_application(self, application_id: int) -> Application | None:
        return self.db.get(Application, application_id)

    def find_application(self, vacancy_id: int, candidate_id: int) -> Application | None:
        return self.db.query(Application).filter(
            Application.vacancy_id == vacancy_id, Application.candidate_id == candidate_id
        ).first()

    def applications_for_vacancy(self, vacancy_id: int) -> list[Application]:
        return self.db.query(Application).filter(Application.vacancy_id == vacancy_id).order_by(Application.id).all()

    def applications_for_candidate(self, candidate_id: int) -> list[Application]:
        return self.db.query(Application).filter(Application.candidate_id == candidate_id).order_by(Application.id).all()

    def add_application(self, application: Application) -> Application:
        self.db.add(application)
        self.db.commit()
        self.db.refresh(application)
        return application
