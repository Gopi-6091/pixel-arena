import os
import time
from collections import deque
from contextlib import asynccontextmanager
from secrets import token_urlsafe

from fastapi import APIRouter, FastAPI, HTTPException, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import SecretStr
from sqlalchemy import select

from . import cups, history, recovery, sessions
from . import schemas as s
from .accounts import AccountError, create_player
from .admin import router as admin_router
from .database import make_engine
from .dependencies import COOKIE, DB, Active, Principal, authenticated, profile
from .games import router as games_router
from .models import User
from .rooms import router as rooms_router
from .security import hash_password, verify_password


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.engine = make_engine()
    app.state.ui = os.getenv("PIXEL_ARENA_ORIGIN", "http://127.0.0.1:5173")
    app.state.origins = {app.state.ui}
    if os.getenv("PIXEL_ARENA_ALLOW_SWAGGER", "1") == "1":
        app.state.origins.add("http://127.0.0.1:8000")
    app.state.attempts = {}
    try:
        yield
    finally:
        app.state.engine.dispose()


app = FastAPI(
    title="Pixel Arena",
    lifespan=lifespan,
    description=(
        "Local synthetic accounts only. Mutations require a trusted Origin. "
        "Sign in via POST /api/auth/login; the browser sends an HttpOnly cookie automatically. "
        "Locked operations require an active session. Admin operations require the admin role. "
        "Pages contain up to 10 records. Setup and reset links expire after 15 minutes."
    ),
)

DUMMY = hash_password(SecretStr(token_urlsafe()))
LIMITED = {
    "/api/auth/recovery-codes",
    "/api/auth/recover",
    "/api/games/tic-tac-toe/cups/join",
    "/api/games/tic-tac-toe/private/join",
    "/api/auth/login",
    "/api/auth/register",
    "/api/auth/complete-setup",
    "/api/admin/users",
}


@app.middleware("http")
async def protect(request: Request, call_next):
    if request.method not in {"GET", "HEAD", "OPTIONS"}:
        if request.headers.get("origin") not in app.state.origins:
            return JSONResponse({"detail": "Untrusted origin."}, 403)
        path = request.url.path.rstrip("/")
        if path.endswith("/reset-password"):
            path = "/api/admin/users"
        if path in LIMITED:
            key = (request.client.host if request.client else "local", path)
            hits = app.state.attempts.setdefault(key, deque())
            stamp = time.monotonic()
            while hits and hits[0] <= stamp - 60:
                hits.popleft()
            if len(hits) >= 10:
                return JSONResponse(
                    {"detail": "Too many attempts. Try again in a minute."}, 429
                )
            hits.append(stamp)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store"
    return response


@app.exception_handler(RequestValidationError)
async def invalid(request, exc):
    return JSONResponse(
        {"detail": "Invalid request. Check the fields and try again."}, 422
    )


api = APIRouter(
    prefix="/api",
    responses={code: {"model": s.Error} for code in (401, 403, 404, 409, 422, 429)},
)


@api.get("/health")
def health() -> s.Message:
    return s.Message(message="OK")


@api.post("/auth/register", status_code=201)
def register(request: Request, data: s.NewAccount) -> s.Profile:
    try:
        return create_player(request.app.state.engine, data)
    except AccountError as error:
        raise HTTPException(409, str(error)) from None


@api.post("/auth/login")
def login(data: s.Login, request: Request, response: Response, db: DB) -> s.Profile:
    identifier = data.identifier.strip()
    if "@" in identifier:
        try:
            identifier = s.normalize_email(identifier)
        except ValueError:
            identifier = "@"
    condition = (
        User.email == identifier.lower()
        if "@" in identifier
        else User.username == identifier
    )
    user = db.scalar(select(User).where(condition))
    valid = verify_password(
        (user.password_hash if user else None) or DUMMY, data.password
    )
    if not valid or not user or user.status != "active":
        raise HTTPException(401, "Incorrect username or password.")
    response.set_cookie(
        COOKIE,
        sessions.start(db, user, request.cookies.get(COOKIE)),
        httponly=True,
        secure=request.url.scheme == "https"
        or request.headers["origin"].startswith("https://"),
        samesite="lax",
    )
    return profile(db, user)


@api.get("/auth/me")
def me(db: DB, active: Active, renew: bool = True) -> s.SessionProfile:
    """Use renew=false for passive checks that must not extend the session."""
    user, record = authenticated(active) if renew else active
    remaining = (record.expires_at - sessions.now()).total_seconds()
    if remaining <= 0:
        raise HTTPException(401, "Sign in required.")
    return s.SessionProfile(
        **profile(db, user).model_dump(), remaining_ms=int(remaining * 1000)
    )


@api.post("/auth/logout")
def logout(response: Response, principal: Principal) -> s.Message:
    sessions.end(principal[1], sessions.now())
    response.delete_cookie(COOKIE, httponly=True, secure=COOKIE.startswith("__Host-"))
    return s.Message(message="Signed out.")


@api.post("/auth/complete-setup")
def complete_setup(db: DB, data: s.Completion) -> s.Message:
    if not sessions.complete(db, data):
        raise HTTPException(422, "Invalid or expired link.")
    return s.Message(message="Password saved. Sign in to continue.")


@api.get("/games")
def games(principal: Principal) -> list[s.Game]:
    return [s.Game(title="Tic-Tac-Toe", playable=True)]


api.include_router(admin_router)
api.include_router(games_router)
api.include_router(rooms_router)
api.include_router(recovery.router)
api.include_router(history.router)
api.include_router(cups.router)
app.include_router(api)
