from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator
from app.models.vacancy import VacancyStatus, ApplicationStatus


class VacancyBase(BaseModel):
    title: str
    description: str | None = None
    company: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    city: str | None = None
    status: VacancyStatus = VacancyStatus.active
    required_skills: list[str] = []


class VacancyCreate(VacancyBase):
    pass


class VacancyUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    company: str | None = None
    salary_min: float | None = None
    salary_max: float | None = None
    city: str | None = None
    status: VacancyStatus | None = None
    required_skills: list[str] | None = None


class VacancyResponse(VacancyBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    recruiter_id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @field_validator("required_skills", mode="before")
    @classmethod
    def skills_to_names(cls, v):
        return [s.skill_name if hasattr(s, "skill_name") else s for s in v]


class ApplicationCreate(BaseModel):
    resume_id: int


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus


class ApplicationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vacancy_id: int
    candidate_id: int
    resume_id: int
    status: ApplicationStatus
    created_at: datetime | None = None
    updated_at: datetime | None = None
