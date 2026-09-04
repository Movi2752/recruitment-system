from sqlalchemy.orm import Session
from app.models.resume import Resume, Skill


class ResumeRepository:
    def __init__(self, db: Session):
        self.db = db

    def get(self, resume_id: int) -> Resume | None:
        return self.db.get(Resume, resume_id)

    def list_by_user(self, user_id: int) -> list[Resume]:
        return self.db.query(Resume).filter(Resume.user_id == user_id).order_by(Resume.id).all()

    def get_or_create_skills(self, names: list[str]) -> list[Skill]:
        result = []
        for raw in names:
            name = raw.strip().lower()
            if not name:
                continue
            skill = self.db.query(Skill).filter(Skill.name == name).first()
            if skill is None:
                skill = Skill(name=name)
                self.db.add(skill)
                self.db.flush()
            result.append(skill)
        return result

    def add(self, resume: Resume) -> Resume:
        self.db.add(resume)
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def save(self, resume: Resume) -> Resume:
        self.db.commit()
        self.db.refresh(resume)
        return resume

    def delete(self, resume: Resume) -> None:
        self.db.delete(resume)
        self.db.commit()
