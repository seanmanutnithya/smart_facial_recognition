from fastapi import APIRouter, Depends, HTTPException, status
import jwt
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.core.security import SecurityService
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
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


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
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


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    """Return the currently authenticated staff user's profile."""
    return current_user
