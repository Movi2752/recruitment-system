from jose import jwt
from app.config import settings


def auth(user_id: int, role: str) -> dict:
    token = jwt.encode({"sub": str(user_id), "role": role}, settings.jwt_secret, algorithm="HS256")
    return {"Authorization": f"Bearer {token}"}
