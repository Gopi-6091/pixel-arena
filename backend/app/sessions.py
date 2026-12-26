from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from uuid import uuid4

from sqlalchemy import delete, func, select, update
from sqlalchemy.orm import Session

from .models import LoginSession, RecoveryCode, SetupToken, User
from .security import hash_password

IDLE = timedelta(minutes=15)
MAX_AGE = timedelta(hours=8)
LINK_LIFE = timedelta(minutes=15)


def now():
    return datetime.now(UTC).replace(tzinfo=None)


def digest(raw: str):
    return sha256(raw.encode()).hexdigest()


def current(db: Session, raw: str | None):
    if not raw:
        return None
    return db.scalar(
        select(LoginSession).where(
            LoginSession.session_token_hash == digest(raw),
            LoginSession.ended_at.is_(None),
            LoginSession.expires_at > now(),
        )
    )


def end(record, timestamp):
    record.ended_at = record.logout_at = timestamp
    record.end_reason = "logout"


def start(db, user, previous):
    old = current(db, previous)
    stamp = now()
    if old:
        end(old, stamp)
    raw = token_urlsafe(32)
    db.add(
        LoginSession(
            session_id=uuid4().hex,
            login_order=(db.scalar(select(func.max(LoginSession.login_order))) or 0)
            + 1,
            user_id=user.user_id,
            session_token_hash=digest(raw),
            login_at=stamp,
            last_activity_at=stamp,
            expires_at=stamp + IDLE,
        )
    )
    return raw


def revoke(db, user_id, reason):
    if reason == "reset":
        db.execute(delete(RecoveryCode).where(RecoveryCode.user_id == user_id))
    stamp = now()
    db.execute(
        update(LoginSession)
        .where(
            LoginSession.user_id == user_id,
            LoginSession.ended_at.is_(None),
            LoginSession.expires_at > stamp,
        )
        .values(ended_at=stamp, end_reason=reason)
    )


def issue(db, user):
    purpose = "setup" if user.status == "pending_setup" else "reset"
    stamp = now()
    db.execute(
        update(SetupToken)
        .where(
            SetupToken.user_id == user.user_id,
            SetupToken.purpose == purpose,
            SetupToken.used_at.is_(None),
        )
        .values(used_at=stamp)
    )
    raw = token_urlsafe(32)
    db.add(
        SetupToken(
            user_id=user.user_id,
            purpose=purpose,
            token_hash=digest(raw),
            created_at=stamp,
            expires_at=stamp + LINK_LIFE,
        )
    )
    return raw


def complete(db, data):
    # The request holds an immediate transaction through consumption and revocation.
    token = db.scalar(
        select(SetupToken).where(
            SetupToken.token_hash == digest(data.token.get_secret_value()),
            SetupToken.used_at.is_(None),
            SetupToken.expires_at > now(),
        )
    )
    if not token:
        return False
    user = db.get(User, token.user_id)
    if (user.status == "pending_setup") != (token.purpose == "setup"):
        return False
    user.password_hash = hash_password(data.password)
    token.used_at = now()
    if token.purpose == "setup":
        user.status = "active"
    revoke(db, user.user_id, "reset")
    return True
