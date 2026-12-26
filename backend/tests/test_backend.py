from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from secrets import token_urlsafe

import pytest
from alembic import command
from alembic.config import Config
from pydantic import SecretStr, ValidationError
from sqlalchemy import MetaData, Table, func, inspect, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app import bootstrap
from app.accounts import AccountError, bootstrap_admin, create_player, find_profile
from app.database import ROOT, make_engine
from app.models import AdminAuditLog, LoginSession, Plan, User
from app.schemas import NewAccount
from app.security import verify_password


@pytest.fixture
def db(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ARENA_DB", str(tmp_path / "test.sqlite3"))
    command.upgrade(Config(str(ROOT / "alembic.ini")), "head")
    engine = make_engine()
    yield engine
    engine.dispose()


def account(**changes):
    fields = {
        "username": "NeonFox",
        "email": " NeonFox@Example.test ",
        "password": SecretStr(token_urlsafe(24)),
    }
    return NewAccount(**(fields | changes))


def test_fresh_migration(db):
    config = Config(str(ROOT / "alembic.ini"))
    command.upgrade(config, "head")
    command.check(config)
    assert set(inspect(db).get_table_names()) == {
        "alembic_version",
        "game_rounds",
        "cups",
        "cup_seats",
        "recovery_codes",
        "replays",
        "ranking_consent",
        "private_rooms",
        "private_results",
        "account_setup_tokens",
        "gaming_plans",
        "users",
        "admin_audit_logs",
        "login_sessions",
    }
    with Session(db) as session:
        assert set(session.scalars(select(Plan.plan_name).where(Plan.is_active))) == {
            "Free",
            "Premium",
        }
        for model in [User, LoginSession, AdminAuditLog]:
            assert session.scalar(select(func.count()).select_from(model)) == 0


def test_foreign_keys_on_separate_connections(db):
    with db.connect() as first, db.connect() as second:
        for connection in [first, second]:
            assert connection.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1
    now = datetime.now(UTC)
    player = create_player(db, account())
    for row in [
        User(
            username="Rookie",
            email="rookie@example.test",
            plan_id=999,
            status="pending_setup",
        ),
        LoginSession(
            user_id=999,
            session_id="fixture",
            login_order=1,
            session_token_hash=token_urlsafe(),
            login_at=now,
            last_activity_at=now,
            expires_at=now,
        ),
        AdminAuditLog(admin_id=999, action="account_created"),
        AdminAuditLog(
            admin_id=player.user_id, target_user_id=999, action="plan_changed"
        ),
    ]:
        with (
            pytest.raises(IntegrityError, match="FOREIGN KEY"),
            Session(db) as session,
            session.begin(),
        ):
            session.add(row)


def test_player_defaults_lookup_and_password(db):
    data = account()
    result = create_player(db, data)
    assert (result.plan, result.role, result.status, result.phone_number) == (
        "Free",
        "player",
        "active",
        None,
    )
    assert result.username == "NeonFox"
    assert result.email == "neonfox@example.test"
    assert (
        find_profile(db, "neonfox")
        == find_profile(db, " NEONFOX@example.test ")
        == result
    )
    assert find_profile(db, "Missing") is None
    assert set(result.model_dump()) == {
        "user_id",
        "username",
        "email",
        "phone_number",
        "plan",
        "role",
        "status",
    }
    assert "password" not in data.model_dump()
    assert data.password.get_secret_value() not in repr(data)
    with Session(db) as session:
        encoded = session.scalar(select(User.password_hash))
        assert verify_password(encoded, data.password)
        assert not verify_password(encoded, SecretStr(token_urlsafe()))
        assert not verify_password(None, data.password)
        assert not verify_password("$argon2id$invalid", data.password)
    other = create_player(
        db,
        account(
            username="Other",
            email="other@example.test",
            password=data.password,
            phone_number="+0012345678",
        ),
    )
    assert other.phone_number == "+0012345678"
    with Session(db) as session:
        assert len(set(session.scalars(select(User.password_hash)))) == 2


@pytest.mark.parametrize(
    "changes",
    [
        {"username": "NEONFOX", "email": "other@example.test"},
        {"username": "Other", "email": "NEONFOX@EXAMPLE.TEST"},
    ],
)
def test_duplicate_rollback(db, changes):
    create_player(db, account())
    with pytest.raises(AccountError, match="already in use"):
        create_player(db, account(**changes))
    with Session(db) as session:
        assert session.scalar(select(func.count(User.user_id))) == 1


@pytest.mark.parametrize(
    "changes",
    [
        {"username": "ab"},
        {"username": "A" * 25},
        {"username": "A.B"},
        {"username": "Åbc"},
        {"email": "invalid"},
        {"phone_number": "123abc"},
        {"role": "admin"},
        {"plan_id": 2},
        {"status": "active"},
        {"password": SecretStr(token_urlsafe(5))},
        {"password": SecretStr(token_urlsafe(130))},
    ],
)
def test_invalid_input(changes):
    with pytest.raises(ValidationError):
        account(**changes)


def test_missing_hash_rejected(db):
    with (
        pytest.raises(IntegrityError, match="requires_hash"),
        Session(db) as session,
        session.begin(),
    ):
        session.add(
            User(
                username="Example",
                email="name@example.test",
                plan_id=session.scalar(select(Plan.plan_id)),
            )
        )


def test_only_one_bootstrap_can_win(db):
    def attempt(i):
        try:
            return bootstrap_admin(
                db, account(username=f"Admin{i}", email=f"admin{i}@example.test")
            ).role
        except AccountError as error:
            return str(error)

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(attempt, range(2))) == [
            "An administrator already exists.",
            "admin",
        ]


def test_cli(db, monkeypatch, capsys):
    monkeypatch.setattr(bootstrap.sys.stdin, "isatty", lambda: False)
    assert bootstrap.main() == 1
    monkeypatch.setattr(bootstrap.sys.stdin, "isatty", lambda: True)
    values = iter(["Admin", "admin@example.test"] * 2)
    monkeypatch.setattr("builtins.input", lambda _: next(values))
    secret = token_urlsafe(24)
    prompts = iter([secret, token_urlsafe(), secret, secret])
    monkeypatch.setattr(bootstrap, "getpass", lambda _: next(prompts))
    assert bootstrap.main() == 1
    assert find_profile(db, "Admin") is None
    assert bootstrap.main() == 0
    assert find_profile(db, "Admin").role == "admin"
    out, err = capsys.readouterr()
    assert secret not in out + err and "$argon2" not in out + err


def test_upgrade_existing_sessions(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ARENA_DB", str(tmp_path / "existing.sqlite3"))
    config = Config(str(ROOT / "alembic.ini"))
    command.upgrade(config, "658264ce5015")
    engine = make_engine()
    player = create_player(engine, account())
    previous = Table("login_sessions", MetaData(), autoload_with=engine)
    now = datetime.now(UTC)
    with engine.begin() as connection:
        for name in ("first", "second"):
            connection.execute(
                previous.insert().values(
                    session_id=name,
                    user_id=player.user_id,
                    session_token_hash=token_urlsafe(32),
                    login_at=now,
                    last_activity_at=now,
                    expires_at=now,
                )
            )
    command.upgrade(config, "head")
    command.check(config)
    with Session(engine) as session:
        rows = session.scalars(
            select(LoginSession).order_by(LoginSession.login_order)
        ).all()
        assert [(row.session_id, row.login_order, row.user_id) for row in rows] == [
            ("first", 1, player.user_id),
            ("second", 2, player.user_id),
        ]
        assert (
            not session.connection().exec_driver_sql("PRAGMA foreign_key_check").all()
        )
    engine.dispose()
