from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session as DbSession

from config.database import get_db
from constant.attendance import ROLE_ADMIN
from models.tables import User
from utils.errors import AppError, forbidden
from utils.security import decode_token

_bearer = HTTPBearer(auto_error=False)


def get_current_user(creds: HTTPAuthorizationCredentials | None = Depends(_bearer),
                     db: DbSession = Depends(get_db)) -> User:
    if creds is None:
        raise AppError(401, "UNAUTHORIZED", "Missing bearer token")
    payload = decode_token(creds.credentials, "access")
    user = db.get(User, int(payload["sub"]))
    if user is None or not user.is_active:
        raise AppError(401, "UNAUTHORIZED", "User not found or inactive")
    return user


def require_admin(user: User = Depends(get_current_user)) -> User:
    if user.role != ROLE_ADMIN:
        raise forbidden("Admin only")
    return user
