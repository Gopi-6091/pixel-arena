import os
from typing import Annotated

from fastapi import Depends, HTTPException, Request
from fastapi.security import APIKeyCookie
from sqlalchemy.orm import Session

from . import sessions
from .accounts import profile_for
from .models import Plan, User

COOKIE = os.getenv("PIXEL_ARENA_COOKIE", "arena_session")
CookieValue = Annotated[
    str | None, Depends(APIKeyCookie(name=COOKIE, auto_error=False))
]


def transaction(request: Request):
    with Session(request.app.state.engine) as db, db.begin():
        db.connection(execution_options={"immediate": True})
        yield db


DB = Annotated[Session, Depends(transaction, scope="function")]


def active_session(db: DB, raw: CookieValue):
    record = sessions.current(db, raw)
    user = db.get(User, record.user_id) if record else None
    if not user or user.status != "active":
        raise HTTPException(401, "Sign in required.")
    return user, record


Active = Annotated[tuple, Depends(active_session)]


def authenticated(active: Active):
    user, record = active
    stamp = sessions.now()
    record.last_activity_at = stamp
    record.expires_at = min(stamp + sessions.IDLE, record.login_at + sessions.MAX_AGE)
    return user, record


Principal = Annotated[tuple, Depends(authenticated)]


def administrator(principal: Principal):
    user, _ = principal
    if user.role != "admin":
        raise HTTPException(403, "Administrator access required.")
    return user


Admin = Annotated[User, Depends(administrator)]


def profile(db, user):
    return profile_for(user, db.get(Plan, user.plan_id).plan_name)
