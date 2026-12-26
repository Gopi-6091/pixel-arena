"""Offline backup-code recovery. Codes are returned only on rotation."""

from secrets import token_urlsafe

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, SecretStr
from sqlalchemy import delete, update

from . import sessions
from .dependencies import DB, Principal
from .models import RecoveryCode, SetupToken, User
from .schemas import Input, Message
from .security import hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Recovery"])


class Confirm(Input):
    password: SecretStr = Field(min_length=1, max_length=128, repr=False)


class Reset(Input):
    code: SecretStr = Field(min_length=1, max_length=128, repr=False)
    password: SecretStr = Field(min_length=15, max_length=128, repr=False)


class Codes(BaseModel):
    codes: list[str] = Field(repr=False)


@router.post("/recovery-codes")
def generate(data: Confirm, db: DB, principal: Principal) -> Codes:
    user = principal[0]
    if not verify_password(user.password_hash, data.password):
        raise HTTPException(403, "Password confirmation failed.")
    db.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user.user_id))
    codes = [token_urlsafe(24) for _ in range(5)]
    db.add_all(
        RecoveryCode(user_id=user.user_id, digest=sessions.digest(c)) for c in codes
    )
    return Codes(codes=codes)


@router.post("/recover")
def recover(data: Reset, db: DB) -> Message:
    code = db.get(RecoveryCode, sessions.digest(data.code.get_secret_value()))
    user = db.get(User, code.user_id) if code else None
    if not user or user.status != "active":
        raise HTTPException(422, "Recovery code unavailable.")
    user.password_hash = hash_password(data.password)
    db.execute(
        update(SetupToken)
        .where(SetupToken.user_id == user.user_id, SetupToken.used_at.is_(None))
        .values(used_at=sessions.now())
    )
    sessions.revoke(db, user.user_id, "reset")
    return Message(message="Password saved. Sign in and generate new recovery codes.")
