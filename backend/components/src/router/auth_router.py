from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from components.src.config.database import get_db
from components.src.controller import auth_controller
from components.src.middleware.auth import get_current_user
from components.src.model.user import User
from components.src.validate.auth import LoginRequest, RefreshRequest, TokenResponse, UserOut

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Authenticate a staff user and return access + refresh JWT tokens."""
    return auth_controller.login_user(body, db)


@router.post("/refresh", response_model=TokenResponse)
def refresh_token(body: RefreshRequest, db: Session = Depends(get_db)) -> TokenResponse:
    """Exchange a valid refresh token for a new access + refresh token pair."""
    return auth_controller.refresh_user_token(body, db)


@router.get("/me", response_model=UserOut)
def get_me(current_user: User = Depends(get_current_user)) -> User:
    """Return the currently authenticated staff user's profile."""
    return current_user
