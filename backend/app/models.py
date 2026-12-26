"""SQLite timestamps are UTC, stored without a timezone offset."""

from datetime import datetime

from sqlalchemy import CheckConstraint, ForeignKey, String, func, text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    pass


class Plan(Base):
    __tablename__ = "gaming_plans"

    plan_id: Mapped[int] = mapped_column(primary_key=True)
    plan_name: Mapped[str] = mapped_column(unique=True)
    description: Mapped[str]
    is_active: Mapped[bool] = mapped_column(server_default=text("1"))


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('player','admin')", name="valid_role"),
        CheckConstraint(
            "status IN ('active','suspended','pending_setup')", name="valid_status"
        ),
        CheckConstraint(
            "status = 'pending_setup' OR password_hash IS NOT NULL",
            name="requires_hash",
        ),
        CheckConstraint(
            "password_hash IS NULL OR password_hash GLOB '$argon2id$*'",
            name="argon2id_only",
        ),
        CheckConstraint("email = lower(trim(email))", name="normalized_email"),
        CheckConstraint(
            "length(username) BETWEEN 3 AND 24 AND username NOT GLOB '*[^a-zA-Z0-9_]*'",
            name="valid_handle",
        ),
    )

    user_id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(collation="NOCASE"), unique=True)
    email: Mapped[str] = mapped_column(unique=True)
    phone_number: Mapped[str | None]
    password_hash: Mapped[str | None] = mapped_column(deferred=True)
    role: Mapped[str] = mapped_column(server_default="player")
    status: Mapped[str] = mapped_column(server_default="active")
    plan_id: Mapped[int] = mapped_column(ForeignKey("gaming_plans.plan_id"))
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp()
    )
    updated_at: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp(), onupdate=func.current_timestamp()
    )


class LoginSession(Base):
    __tablename__ = "login_sessions"
    __table_args__ = (
        CheckConstraint(
            "end_reason IN ('logout','expired','suspended','reset','game_start')",
            name="valid_reason",
        ),
    )

    session_id: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), index=True)
    session_token_hash: Mapped[str] = mapped_column(unique=True, deferred=True)
    login_order: Mapped[int] = mapped_column(unique=True)
    login_at: Mapped[datetime]
    last_activity_at: Mapped[datetime]
    logout_at: Mapped[datetime | None]
    expires_at: Mapped[datetime]
    ended_at: Mapped[datetime | None]
    end_reason: Mapped[str | None]


class AdminAuditLog(Base):
    __tablename__ = "admin_audit_logs"
    __table_args__ = (
        CheckConstraint(
            "action IN ('account_created','reset_initiated','plan_changed','suspended','reactivated')",
            name="valid_action",
        ),
    )

    audit_id: Mapped[int] = mapped_column(primary_key=True)
    admin_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"))
    target_user_id: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))
    action: Mapped[str]
    created_at: Mapped[datetime] = mapped_column(
        server_default=func.current_timestamp()
    )


class SetupToken(Base):
    __tablename__ = "account_setup_tokens"
    __table_args__ = (
        CheckConstraint("purpose IN ('setup','reset')", name="valid_purpose"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), index=True)
    purpose: Mapped[str]
    token_hash: Mapped[str] = mapped_column(unique=True, deferred=True)
    created_at: Mapped[datetime]
    expires_at: Mapped[datetime]
    used_at: Mapped[datetime | None]


class GameRound(Base):
    __tablename__ = "game_rounds"
    __table_args__ = (
        CheckConstraint(
            "difficulty IN ('easy','normal','hard')", name="valid_difficulty"
        ),
        CheckConstraint("result IN ('X','O','draw')", name="valid_result"),
        CheckConstraint(
            "length(board) = 9 AND board NOT GLOB '*[^XO.]*'", name="valid_board"
        ),
    )
    round_id: Mapped[str] = mapped_column(primary_key=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("login_sessions.session_id"), index=True
    )
    difficulty: Mapped[str | None]
    moves: Mapped[str | None]
    board: Mapped[str]
    result: Mapped[str | None]


class PrivateRoom(Base):
    __tablename__ = "private_rooms"
    room_id: Mapped[str] = mapped_column(primary_key=True)
    invite_hash: Mapped[str | None] = mapped_column(unique=True)
    host: Mapped[str] = mapped_column(ForeignKey("login_sessions.session_id"))
    guest: Mapped[str | None] = mapped_column(ForeignKey("login_sessions.session_id"))
    host_seen: Mapped[datetime]
    guest_seen: Mapped[datetime | None]
    expires: Mapped[datetime]
    number: Mapped[int]
    moves: Mapped[str | None]
    board: Mapped[str]
    vote: Mapped[str | None]
    cup_id: Mapped[int | None] = mapped_column(ForeignKey("cups.id"))
    final: Mapped[bool | None]


class PrivateResult(Base):
    __tablename__ = "private_results"
    room_id: Mapped[str] = mapped_column(primary_key=True)
    number: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(
        ForeignKey("users.user_id"), primary_key=True, index=True
    )
    outcome: Mapped[str]


class RecoveryCode(Base):
    __tablename__ = "recovery_codes"
    digest: Mapped[str] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), index=True)


class Replay(Base):
    __tablename__ = "replays"
    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), index=True)
    opponent: Mapped[str]
    mark: Mapped[str]
    moves: Mapped[str]
    result: Mapped[str]
    played: Mapped[datetime]


class RankingConsent(Base):
    __tablename__ = "ranking_consent"
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), primary_key=True)


class Cup(Base):
    __tablename__ = "cups"
    id: Mapped[int] = mapped_column(primary_key=True)
    invite_hash: Mapped[str | None] = mapped_column(unique=True)
    expires: Mapped[datetime]
    cancelled: Mapped[bool] = mapped_column(default=False)
    champion: Mapped[int | None] = mapped_column(ForeignKey("users.user_id"))


class Seat(Base):
    __tablename__ = "cup_seats"
    cup_id: Mapped[int] = mapped_column(ForeignKey("cups.id"), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.user_id"), primary_key=True)
    position: Mapped[int]
    ready: Mapped[str | None] = mapped_column(ForeignKey("login_sessions.session_id"))
    finalist: Mapped[bool] = mapped_column(default=False)
