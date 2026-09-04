from datetime import datetime, timedelta, timezone
import bcrypt
from fastapi import HTTPException, status
from jose import jwt
from sqlalchemy.orm import Session
from app.config import settings
from app.models.user import User, UserRole
from app.repositories.user_repository import UserRepository
from app.schemas.user import UserCreate, UserUpdate, TokenResponse


def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()


def verify_password(password: str, password_hash: str) -> bool:
    return bcrypt.checkpw(password.encode(), password_hash.encode())


class AuthService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        if data.role == UserRole.admin:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Admin registration is not allowed")
        if self.repo.get_by_email(data.email):
            raise HTTPException(status.HTTP_409_CONFLICT, "Email already registered")
        user = User(
            email=data.email,
            password_hash=hash_password(data.password),
            first_name=data.first_name,
            last_name=data.last_name,
            role=data.role,
        )
        return self.repo.add(user)

    def authenticate(self, email: str, password: str) -> TokenResponse | None:
        user = self.repo.get_by_email(email)
        if user is None or not user.is_active or not verify_password(password, user.password_hash):
            return None
        expire = datetime.now(timezone.utc) + timedelta(minutes=settings.jwt_expire_minutes)
        token = jwt.encode(
            {"sub": str(user.id), "role": user.role.value, "exp": expire},
            settings.jwt_secret, algorithm="HS256",
        )
        return TokenResponse(access_token=token)

    def get_user(self, user_id: int) -> User:
        user = self.repo.get(user_id)
        if user is None:
            raise HTTPException(status.HTTP_404_NOT_FOUND, "User not found")
        return user

    def update_profile(self, user_id: int, data: UserUpdate) -> User:
        user = self.get_user(user_id)
        for field, value in data.model_dump(exclude_none=True).items():
            setattr(user, field, value)
        return self.repo.save(user)

    def list_users(self) -> list[User]:
        return self.repo.list()

    def set_active(self, user_id: int, is_active: bool) -> User:
        user = self.get_user(user_id)
        if user.role == UserRole.admin:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Cannot block administrator")
        user.is_active = is_active
        return self.repo.save(user)

    def ensure_admin(self, email: str, password: str) -> None:
        if email and password and self.repo.get_by_email(email) is None:
            self.repo.add(User(
                email=email, password_hash=hash_password(password),
                first_name="System", last_name="Administrator", role=UserRole.admin,
            ))
