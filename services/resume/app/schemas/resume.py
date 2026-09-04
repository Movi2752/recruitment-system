from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator


class ResumeBase(BaseModel):
    title: str
    summary: str | None = None
    experience_years: int = 0
    salary_expectation: float | None = None
    city: str | None = None
    skills: list[str] = []


class ResumeCreate(ResumeBase):
    pass


class ResumeUpdate(BaseModel):
    title: str | None = None
    summary: str | None = None
    experience_years: int | None = None
    salary_expectation: float | None = None
    city: str | None = None
    skills: list[str] | None = None


class ResumeResponse(ResumeBase):
    model_config = ConfigDict(from_attributes=True)

    id: int
    user_id: int
    created_at: datetime | None = None
    updated_at: datetime | None = None

    @field_validator("skills", mode="before")
    @classmethod
    def skills_to_names(cls, v):
        return [s.name if hasattr(s, "name") else s for s in v]
