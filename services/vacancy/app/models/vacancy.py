import enum
from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Enum, UniqueConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class VacancyStatus(str, enum.Enum):
    draft = "draft"
    active = "active"
    closed = "closed"


class ApplicationStatus(str, enum.Enum):
    new = "new"
    viewed = "viewed"
    rejected = "rejected"
    invited = "invited"


class Vacancy(Base):
    __tablename__ = "vacancies"
    id = Column(Integer, primary_key=True)
    recruiter_id = Column(Integer, nullable=False, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    company = Column(String)
    salary_min = Column(Float)
    salary_max = Column(Float)
    city = Column(String, index=True)
    status = Column(Enum(VacancyStatus), default=VacancyStatus.draft, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    required_skills = relationship(
        "RequiredSkill", cascade="all, delete-orphan", lazy="joined"
    )
    applications = relationship("Application", cascade="all, delete-orphan")


class RequiredSkill(Base):
    __tablename__ = "required_skills"
    id = Column(Integer, primary_key=True)
    vacancy_id = Column(ForeignKey("vacancies.id"), nullable=False, index=True)
    skill_name = Column(String, nullable=False)


class Application(Base):
    __tablename__ = "applications"
    __table_args__ = (UniqueConstraint("vacancy_id", "candidate_id", name="uq_application"),)
    id = Column(Integer, primary_key=True)
    vacancy_id = Column(ForeignKey("vacancies.id"), nullable=False, index=True)
    candidate_id = Column(Integer, nullable=False, index=True)
    resume_id = Column(Integer, nullable=False)
    status = Column(Enum(ApplicationStatus), default=ApplicationStatus.new, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
