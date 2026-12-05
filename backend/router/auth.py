from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session as DbSession

from config.database import get_db
from controller import auth as ctl
from middleware.auth import get_current_user
from models.tables import User
from validate.schemas import LoginIn, RefreshIn, TokenOut, UserOut

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, db: DbSession = Depends(get_db)):
    return ctl.login(db, body)


@router.post("/refresh", response_model=TokenOut)
def refresh(body: RefreshIn, db: DbSession = Depends(get_db)):
    return ctl.refresh(db, body)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return ctl.me(user)
