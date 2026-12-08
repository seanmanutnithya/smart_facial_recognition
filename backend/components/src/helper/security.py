from datetime import datetime, timedelta, timezone
from typing import Any

import jwt
from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

from components.src.config.config import settings
from components.src.constant.constants import (
    ACCESS_TOKEN_EXPIRE_MINUTES,
    ALGORITHM,
    REFRESH_TOKEN_EXPIRE_DAYS,
)

password_hasher = PasswordHash.recommended()


class SecurityService:
    """Handles password hashing and JWT token creation/verification."""

    @staticmethod
    def hash_password(password: str) -> str:
        """Hash a plain-text password using Argon2."""
        return password_hasher.hash(password)

    @staticmethod
    def verify_password(plain_password: str, hashed_password: str) -> bool:
        """Verify a plain-text password against a stored hash."""
        try:
            return password_hasher.verify(plain_password, hashed_password)
        except UnknownHashError:
            return False

    @staticmethod
    def create_token(
        user_id: int, role: str, token_type: str, expires_delta: timedelta
    ) -> str:
        """Create a signed JWT token."""
        now = datetime.now(timezone.utc)
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "role": role,
            "type": token_type,
            "iat": now,
            "exp": now + expires_delta,
        }
        return jwt.encode(payload, settings.secret_key, algorithm=ALGORITHM)

    @classmethod
    def create_access_token(cls, user_id: int, role: str) -> str:
        return cls.create_token(
            user_id=user_id,
            role=role,
            token_type="access",
            expires_delta=timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        )

    @classmethod
    def create_refresh_token(cls, user_id: int, role: str) -> str:
        return cls.create_token(
            user_id=user_id,
            role=role,
            token_type="refresh",
            expires_delta=timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        )

    @staticmethod
    def decode_token(token: str) -> dict[str, Any]:
        """Decode and validate a JWT token. Raises jwt.PyJWTError on failure."""
        return jwt.decode(token, settings.secret_key, algorithms=[ALGORITHM])
