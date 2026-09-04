from sqlalchemy import (
    Column, Integer, String, Float, DateTime, ForeignKey, Table
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base

resume_skills = Table(
    "resume_skills", Base.metadata,
    Column("resume_id", ForeignKey("resumes.id"), primary_key=True),
    Column("skill_id", ForeignKey("skills.id"), primary_key=True),
)


class Skill(Base):
    __tablename__ = "skills"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)


class Resume(Base):
    __tablename__ = "resumes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, nullable=False, index=True)
    title = Column(String, nullable=False)
    summary = Column(String)
    experience_years = Column(Integer, default=0)
    salary_expectation = Column(Float)
    city = Column(String, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    skills = relationship("Skill", secondary=resume_skills, lazy="joined")
