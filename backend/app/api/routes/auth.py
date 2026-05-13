from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_user
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models.entities import UserAccount
from app.schemas.auth import LoginRequest, TokenResponse, UserInfo
from app.schemas.common import MessageResponse
from app.services.audit import write_audit_log


router = APIRouter()


@router.post("/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request, db: Session = Depends(get_db)) -> TokenResponse:
    user = db.scalar(select(UserAccount).where(UserAccount.username == payload.username, UserAccount.status.is_(True)))
    if user is None or not verify_password(payload.password, user.password_hash):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password.")

    user.last_login_at = datetime.utcnow()
    db.commit()
    write_audit_log(db, module="auth", action="login", detail=f"User {user.username} logged in.", request=request, user_id=user.id)
    return TokenResponse(access_token=create_access_token(user.username))


@router.post("/logout", response_model=MessageResponse)
def logout(
    request: Request,
    current_user: UserAccount = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> MessageResponse:
    write_audit_log(
        db,
        module="auth",
        action="logout",
        detail=f"User {current_user.username} logged out.",
        request=request,
        user_id=current_user.id,
    )
    return MessageResponse(message="Logged out successfully.")


@router.get("/me", response_model=UserInfo)
def me(current_user: UserAccount = Depends(get_current_admin)) -> UserInfo:
    return current_user
