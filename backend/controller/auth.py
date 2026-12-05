from sqlalchemy.orm import Session as DbSession

from models.tables import User
from service import auth as svc


def login(db: DbSession, body) -> dict:
    return svc.login(db, body.username, body.password)


def refresh(db: DbSession, body) -> dict:
    return svc.refresh(db, body.refresh_token)


def me(user: User) -> dict:
    return {"id": user.id, "username": user.username, "full_name": user.full_name, "role": user.role}
