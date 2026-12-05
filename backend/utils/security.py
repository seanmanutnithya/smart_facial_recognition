from datetime import datetime, timedelta, timezone

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from config.settings import get_settings
from utils.errors import AppError

_ph = PasswordHasher()
_ALGO = "HS256"


def hash_password(password: str) -> str:
    return _ph.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    try:
        return _ph.verify(password_hash, password)
    except (VerificationError, InvalidHashError):  # wrong password OR placeholder hash
        return False


def create_token(user_id: int, role: str, kind: str, expires: timedelta) -> str:
    now = datetime.now(timezone.utc)
    payload = {"sub": str(user_id), "role": role, "kind": kind, "iat": now, "exp": now + expires}
    return jwt.encode(payload, get_settings().jwt_secret, algorithm=_ALGO)


def decode_token(token: str, kind: str) -> dict:
    try:
        payload = jwt.decode(token, get_settings().jwt_secret, algorithms=[_ALGO])
    except jwt.PyJWTError:
        raise AppError(401, "UNAUTHORIZED", "Invalid or expired token")
    if payload.get("kind") != kind:
        raise AppError(401, "UNAUTHORIZED", "Wrong token type")
    return payload
