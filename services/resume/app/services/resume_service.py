from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from app.models.resume import Resume
from app.repositories.resume_repository import ResumeRepository
from app.schemas.resume import ResumeCreate, ResumeUpdate


class ResumeService:
    def __init__(self, db: Session):
        self.repo = ResumeRepository(db)

    def create(self, user: dict, data: ResumeCreate) -> Resume:
        resume = Resume(
            user_id=user["id"], title=data.title, summary=data.summary,
            experience_years=data.experience_years,
            salary_expectation=data.salary_expectation, city=data.city,
        )
        resume.skills = self.repo.get_or_create_skills(data.skills)
        return self.repo.add(resume)

    def get(self, resume_id: int, user: dict) -> Resume:
        resume = self.repo.get(resume_id)
        if resume is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "Resume not found")
        if user["role"] == "candidate" and resume.user_id != user["id"]:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Forbidden")
        return resume

    def my_resumes(self, user: dict) -> list[Resume]:
        return self.repo.list_by_user(user["id"])

    def update(self, resume_id: int, user: dict, data: ResumeUpdate) -> Resume:
        resume = self.get(resume_id, user)
        if resume.user_id != user["id"]:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Only owner can edit resume")
        payload = data.model_dump(exclude_none=True)
        skills = payload.pop("skills", None)
        for field, value in payload.items():
            setattr(resume, field, value)
        if skills is not None:
            resume.skills = self.repo.get_or_create_skills(skills)
        return self.repo.save(resume)

    def delete(self, resume_id: int, user: dict) -> None:
        resume = self.get(resume_id, user)
        if resume.user_id != user["id"] and user["role"] != "admin":
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Only owner or admin can delete resume")
        self.repo.delete(resume)
