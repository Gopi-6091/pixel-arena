from sqlalchemy import Engine, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .models import Plan, User
from .schemas import NewAccount, Profile, normalize_email
from .security import hash_password


class AccountError(Exception):
    """Safe account creation failure for the local CLI."""


def profile_for(user: User, plan: str) -> Profile:
    return Profile(
        user_id=user.user_id,
        username=user.username,
        email=user.email,
        phone_number=user.phone_number,
        role=user.role,
        status=user.status,
        plan=plan,
    )


def find_profile(engine: Engine, identifier: str) -> Profile | None:
    if "@" in identifier:
        condition = User.email == normalize_email(identifier)
    else:
        condition = User.username == identifier
    with Session(engine) as session:
        row = session.execute(
            select(User, Plan.plan_name).join(Plan).where(condition)
        ).one_or_none()
        return profile_for(*row) if row else None


def create_player(engine: Engine, account: NewAccount) -> Profile:
    return _create(engine, account, first_admin=False)


def bootstrap_admin(engine: Engine, account: NewAccount) -> Profile:
    return _create(engine, account, first_admin=True)


def _create(engine: Engine, account: NewAccount, *, first_admin: bool) -> Profile:
    encoded = hash_password(account.password)
    with Session(engine) as session, session.begin():
        session.connection(execution_options={"immediate": True})
        if (
            first_admin
            and session.scalar(select(User.user_id).where(User.role == "admin"))
            is not None
        ):
            raise AccountError("An administrator already exists.")
        plan = session.scalar(
            select(Plan).where(Plan.plan_name == "Free", Plan.is_active)
        )
        if plan is None:
            raise AccountError("Free plan unavailable.")
        user = User(
            username=account.username,
            email=account.email,
            phone_number=account.phone_number,
            password_hash=encoded,
            role="admin" if first_admin else "player",
            status="active",
            plan_id=plan.plan_id,
        )
        session.add(user)
        try:
            session.flush()
        except IntegrityError as exc:
            if (
                getattr(exc.orig, "sqlite_errorname", None)
                == "SQLITE_CONSTRAINT_UNIQUE"
            ):
                raise AccountError("Username or email already in use.") from None
            raise
        return profile_for(user, plan.plan_name)
