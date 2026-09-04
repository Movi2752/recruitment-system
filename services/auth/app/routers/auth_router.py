from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.schemas.user import (
    UserCreate, UserLogin, UserUpdate, UserResponse, UserAdminResponse, TokenResponse
)
from app.services.auth_service import AuthService
from app.dependencies import get_db, get_current_user, require_role

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=201)
def register(data: UserCreate, db: Session = Depends(get_db)):
    return AuthService(db).register(data)


@router.post("/login", response_model=TokenResponse)
def login(data: UserLogin, db: Session = Depends(get_db)):
    token = AuthService(db).authenticate(data.email, data.password)
    if token is None:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "Invalid credentials"
        )
    return token


@router.get("/me", response_model=UserResponse)
def me(user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return AuthService(db).get_user(user["id"])


@router.put("/me", response_model=UserResponse)
def update_me(data: UserUpdate, user: dict = Depends(get_current_user), db: Session = Depends(get_db)):
    return AuthService(db).update_profile(user["id"], data)


@router.get("/users", response_model=list[UserAdminResponse])
def list_users(user: dict = Depends(require_role("admin")), db: Session = Depends(get_db)):
    return AuthService(db).list_users()


@router.put("/users/{user_id}/block", response_model=UserAdminResponse)
def block_user(user_id: int, is_active: bool = False,
               user: dict = Depends(require_role("admin")), db: Session = Depends(get_db)):
    return AuthService(db).set_active(user_id, is_active)
