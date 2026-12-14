from fastapi import HTTPException, status
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from src.components.helper.security import SecurityService
from src.components.models.user import User
from src.components.validate.auth import LoginRequest, RefreshRequest, TokenResponse


def login_user(body: LoginRequest, db: Session) -> TokenResponse:
    """Authenticate a staff user and return access + refresh JWT tokens."""
    user = db.scalar(select(User).where(User.username == body.username))
    if (
        user is None
        or not user.is_active
        or not SecurityService.verify_password(body.password, user.password_hash)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
        )

    return TokenResponse(
        access_token=SecurityService.create_access_token(user.id, user.role),
        refresh_token=SecurityService.create_refresh_token(user.id, user.role),
    )


def refresh_user_token(body: RefreshRequest, db: Session) -> TokenResponse:
    """Exchange a valid refresh token for a new access + refresh token pair."""
    invalid_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid or expired refresh token",
    )
    try:
        payload = SecurityService.decode_token(body.refresh_token)
        if payload.get("type") != "refresh":
            raise invalid_error
        user_id = int(payload["sub"])
    except (jwt.PyJWTError, KeyError, ValueError):
        raise invalid_error

    user = db.get(User, user_id)
    if user is None or not user.is_active:
        raise invalid_error

    return TokenResponse(
        access_token=SecurityService.create_access_token(user.id, user.role),
        refresh_token=SecurityService.create_refresh_token(user.id, user.role),
    )
