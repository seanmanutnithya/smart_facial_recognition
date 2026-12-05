from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session as DbSession

from config.settings import get_settings
from models.tables import User
from service.audit import write_audit
from utils.errors import AppError
from utils.security import create_token, decode_token, verify_password


def login(db: DbSession, username: str, password: str) -> dict:
    user = db.scalar(select(User).where(User.username == username))
    # same error for unknown user / wrong password / inactive (no user enumeration)
    if not user or not user.is_active or not verify_password(password, user.password_hash):
        raise AppError(401, "INVALID_CREDENTIALS", "Wrong username or password")
    s = get_settings()
    write_audit(db, user.id, "auth.login", "users", user.id)
    db.commit()
    return {
        "access_token": create_token(user.id, user.role, "access", timedelta(minutes=s.access_token_minutes)),
        "refresh_token": create_token(user.id, user.role, "refresh", timedelta(days=s.refresh_token_days)),
        "token_type": "bearer",
    }


def refresh(db: DbSession, refresh_token: str) -> dict:
    payload = decode_token(refresh_token, "refresh")
    user = db.get(User, int(payload["sub"]))
    if not user or not user.is_active:
        raise AppError(401, "UNAUTHORIZED", "User not found or inactive")
    s = get_settings()
    return {"access_token": create_token(user.id, user.role, "access", timedelta(minutes=s.access_token_minutes)),
            "token_type": "bearer"}
