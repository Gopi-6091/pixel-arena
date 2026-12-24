"""Create Pixel Arena account tables

Revision ID: 41019ebed063
Revises:
Create Date: 2026-12-22 11:51:53.316700

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "41019ebed063"
down_revision: str | Sequence[str] | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "gaming_plans",
        sa.Column("plan_id", sa.Integer(), nullable=False),
        sa.Column("plan_name", sa.String(), nullable=False),
        sa.Column("description", sa.String(), nullable=False),
        sa.Column(
            "is_active", sa.Boolean(), server_default=sa.text("1"), nullable=False
        ),
        sa.PrimaryKeyConstraint("plan_id"),
        sa.UniqueConstraint("plan_name"),
    )
    plans = sa.table("gaming_plans", sa.column("plan_name"), sa.column("description"))
    op.bulk_insert(
        plans,
        [
            {"plan_name": "Free", "description": "Standard game access"},
            {
                "plan_name": "Premium",
                "description": "Sample premium plan with the same game access",
            },
        ],
    )
    op.create_table(
        "users",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("username", sa.String(collation="NOCASE"), nullable=False),
        sa.Column("email", sa.String(), nullable=False),
        sa.Column("phone_number", sa.String(), nullable=True),
        sa.Column("password_hash", sa.String(), nullable=True),
        sa.Column("role", sa.String(), server_default="player", nullable=False),
        sa.Column("status", sa.String(), server_default="active", nullable=False),
        sa.Column("plan_id", sa.Integer(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "length(username) BETWEEN 3 AND 24 AND username NOT GLOB '*[^a-zA-Z0-9_]*'",
            name="valid_handle",
        ),
        sa.CheckConstraint(
            "password_hash IS NULL OR password_hash GLOB '$argon2id$*'",
            name="argon2id_only",
        ),
        sa.CheckConstraint("role IN ('player','admin')", name="valid_role"),
        sa.CheckConstraint(
            "status = 'pending_setup' OR password_hash IS NOT NULL",
            name="requires_hash",
        ),
        sa.CheckConstraint(
            "status IN ('active','suspended','pending_setup')", name="valid_status"
        ),
        sa.CheckConstraint("email = lower(trim(email))", name="normalized_email"),
        sa.ForeignKeyConstraint(
            ["plan_id"],
            ["gaming_plans.plan_id"],
        ),
        sa.PrimaryKeyConstraint("user_id"),
        sa.UniqueConstraint("email"),
        sa.UniqueConstraint("username"),
    )
    op.create_table(
        "admin_audit_logs",
        sa.Column("audit_id", sa.Integer(), nullable=False),
        sa.Column("admin_id", sa.Integer(), nullable=False),
        sa.Column("target_user_id", sa.Integer(), nullable=True),
        sa.Column("action", sa.String(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(),
            server_default=sa.text("(CURRENT_TIMESTAMP)"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "action IN ('account_created','reset_initiated','plan_changed','suspended','reactivated')",
            name="valid_action",
        ),
        sa.ForeignKeyConstraint(
            ["admin_id"],
            ["users.user_id"],
        ),
        sa.ForeignKeyConstraint(
            ["target_user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("audit_id"),
    )
    op.create_table(
        "login_sessions",
        sa.Column("session_id", sa.String(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("session_token_hash", sa.String(), nullable=False),
        sa.Column("login_at", sa.DateTime(), nullable=False),
        sa.Column("last_activity_at", sa.DateTime(), nullable=False),
        sa.Column("logout_at", sa.DateTime(), nullable=True),
        sa.Column("expires_at", sa.DateTime(), nullable=False),
        sa.Column("ended_at", sa.DateTime(), nullable=True),
        sa.Column("end_reason", sa.String(), nullable=True),
        sa.CheckConstraint(
            "end_reason IN ('logout','expired','suspended','reset')",
            name="valid_reason",
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("session_id"),
        sa.UniqueConstraint("session_token_hash"),
    )
    op.create_index(
        op.f("ix_login_sessions_user_id"), "login_sessions", ["user_id"], unique=False
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_index(op.f("ix_login_sessions_user_id"), table_name="login_sessions")
    op.drop_table("login_sessions")
    op.drop_table("admin_audit_logs")
    op.drop_table("users")
    op.drop_table("gaming_plans")
