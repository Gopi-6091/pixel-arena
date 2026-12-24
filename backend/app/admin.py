from datetime import UTC
from typing import Annotated, Literal

from fastapi import APIRouter, HTTPException, Query, Request
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError

from . import schemas as s
from . import sessions
from .dependencies import DB, Admin, profile
from .models import AdminAuditLog, LoginSession, Plan, User

router = APIRouter(prefix="/admin", tags=["Administrator only"])
PageNumber = Annotated[int, Query(ge=1, le=1000000)]
SIZE = 10


def page_rows(db, statement, page):
    total = db.scalar(
        select(func.count()).select_from(statement.order_by(None).subquery())
    )
    return total, db.execute(statement.offset((page - 1) * SIZE).limit(SIZE)).all()


def player(db, user_id):
    user = db.get(User, user_id)
    if not user or user.role != "player":
        raise HTTPException(404, "Player not found.")
    return user


def audit(db, admin, user, action):
    db.add(
        AdminAuditLog(
            admin_id=admin.user_id, target_user_id=user.user_id, action=action
        )
    )


@router.get("/users")
def directory(
    db: DB,
    admin: Admin,
    page: PageNumber = 1,
    q: str = Query("", max_length=100),
    status: Literal["active", "suspended", "pending_setup"] | None = None,
) -> s.Page[s.Profile]:
    stmt = select(User).where(User.role == "player").order_by(User.user_id.desc())
    if status:
        stmt = stmt.where(User.status == status)
    if q:
        stmt = stmt.where(
            or_(
                User.username.icontains(q, autoescape=True),
                User.email.icontains(q, autoescape=True),
            )
        )
    total, rows = page_rows(db, stmt, page)
    return s.Page(items=[profile(db, row[0]) for row in rows], total=total)


def link(request, db, user):
    return s.Link(
        user_id=user.user_id,
        link=f"{request.app.state.ui}/setup#{sessions.issue(db, user)}",
    )


@router.post("/users", status_code=201)
def provision(data: s.Identity, request: Request, db: DB, admin: Admin) -> s.Link:
    plan = db.scalar(select(Plan).where(Plan.plan_name == "Free", Plan.is_active))
    if not plan:
        raise HTTPException(409, "Free plan unavailable.")
    user = User(
        **data.model_dump(), role="player", status="pending_setup", plan_id=plan.plan_id
    )
    db.add(user)
    try:
        db.flush()
    except IntegrityError:
        raise HTTPException(409, "Username or email already in use.") from None
    audit(db, admin, user, "account_created")
    return link(request, db, user)


@router.post("/users/{user_id}/reset-password")
def reset(user_id: int, request: Request, db: DB, admin: Admin) -> s.Link:
    user = player(db, user_id)
    audit(db, admin, user, "reset_initiated")
    return link(request, db, user)


@router.patch("/users/{user_id}")
def edit(user_id: int, data: s.Edit, db: DB, admin: Admin) -> s.Profile:
    user = player(db, user_id)
    if (
        not data.model_fields_set
        or None in data.model_dump(exclude_unset=True).values()
    ):
        raise HTTPException(422, "Select a plan or status.")
    if data.plan_id and user.plan_id != data.plan_id:
        plan = db.get(Plan, data.plan_id)
        if not plan or not plan.is_active:
            raise HTTPException(422, "Choose an active plan.")
        user.plan_id = plan.plan_id
        audit(db, admin, user, "plan_changed")
    if data.status and user.status != data.status:
        if user.status == "pending_setup":
            raise HTTPException(409, "Complete setup first.")
        user.status = data.status
        if data.status == "suspended":
            sessions.revoke(db, user_id, "suspended")
        audit(
            db,
            admin,
            user,
            "suspended" if data.status == "suspended" else "reactivated",
        )
    return profile(db, user)


@router.get("/plans")
def plans(db: DB, admin: Admin) -> list[s.PlanView]:
    return list(db.scalars(select(Plan).order_by(Plan.plan_id)))


@router.get("/audit-logs")
def history(db: DB, admin: Admin, page: PageNumber = 1) -> s.Page[s.Audit]:
    total, rows = page_rows(
        db, select(AdminAuditLog).order_by(AdminAuditLog.audit_id.desc()), page
    )
    return s.Page(
        total=total,
        items=[
            s.Audit(
                admin_id=a.admin_id,
                target_user_id=a.target_user_id,
                action=a.action,
                created_at=a.created_at.replace(tzinfo=UTC),
            )
            for (a,) in rows
        ],
    )


def activity(record, name, stamp):
    expired = not record.ended_at and stamp >= record.expires_at
    ended = record.expires_at if expired else record.ended_at
    return s.Activity(
        username=name,
        login_at=record.login_at.replace(tzinfo=UTC),
        last_activity_at=record.last_activity_at.replace(tzinfo=UTC),
        logout_at=record.logout_at.replace(tzinfo=UTC) if record.logout_at else None,
        expires_at=record.expires_at.replace(tzinfo=UTC),
        ended_at=ended.replace(tzinfo=UTC) if ended else None,
        end_reason="expired" if expired else record.end_reason,
        duration_seconds=max(
            0, int(((ended or stamp) - record.login_at).total_seconds())
        ),
    )


@router.get("/sessions")
def session_history(db: DB, admin: Admin, page: PageNumber = 1) -> s.Page[s.Activity]:
    stmt = (
        select(LoginSession, User.username)
        .join(User)
        .order_by(LoginSession.login_at.desc(), LoginSession.login_order.desc())
    )
    total, rows = page_rows(db, stmt, page)
    stamp = sessions.now()
    return s.Page(
        total=total, items=[activity(record, name, stamp) for record, name in rows]
    )
