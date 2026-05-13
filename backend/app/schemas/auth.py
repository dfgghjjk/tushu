from datetime import datetime

from pydantic import BaseModel

from app.schemas.common import ORMBaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class UserInfo(ORMBaseModel):
    id: int
    username: str
    role: str
    last_login_at: datetime | None = None
