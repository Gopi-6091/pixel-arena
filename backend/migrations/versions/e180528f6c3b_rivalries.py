"""rivalries

Revision ID: e180528f6c3b
Revises: a7ebc8e36e4c
Create Date: 2026-12-26 15:15:21.377510

"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e180528f6c3b"
down_revision: str | Sequence[str] | None = "a7ebc8e36e4c"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "cups",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("invite_hash", sa.String(), nullable=True),
        sa.Column("expires", sa.DateTime(), nullable=False),
        sa.Column("cancelled", sa.Boolean(), nullable=False),
        sa.Column("champion", sa.Integer(), nullable=True),
        sa.ForeignKeyConstraint(
            ["champion"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("invite_hash"),
    )
    op.create_table(
        "ranking_consent",
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("user_id"),
    )
    op.create_table(
        "recovery_codes",
        sa.Column("digest", sa.String(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("digest"),
    )
    op.create_index(
        op.f("ix_recovery_codes_user_id"), "recovery_codes", ["user_id"], unique=False
    )
    op.create_table(
        "replays",
        sa.Column("id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("opponent", sa.String(), nullable=False),
        sa.Column("mark", sa.String(), nullable=False),
        sa.Column("moves", sa.String(), nullable=False),
        sa.Column("result", sa.String(), nullable=False),
        sa.Column("played", sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_replays_user_id"), "replays", ["user_id"], unique=False)
    op.create_table(
        "cup_seats",
        sa.Column("cup_id", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("position", sa.Integer(), nullable=False),
        sa.Column("ready", sa.String(), nullable=True),
        sa.Column("finalist", sa.Boolean(), nullable=False),
        sa.ForeignKeyConstraint(
            ["cup_id"],
            ["cups.id"],
        ),
        sa.ForeignKeyConstraint(
            ["ready"],
            ["login_sessions.session_id"],
        ),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("cup_id", "user_id"),
    )
    op.add_column("game_rounds", sa.Column("moves", sa.String(), nullable=True))
    with op.batch_alter_table("private_rooms") as batch:
        batch.add_column(sa.Column("moves", sa.String()))
        batch.add_column(sa.Column("cup_id", sa.Integer()))
        batch.add_column(sa.Column("final", sa.Boolean()))
        batch.create_foreign_key("room_cup", "cups", ["cup_id"], ["id"])


def downgrade() -> None:
    with op.batch_alter_table("private_rooms") as batch:
        batch.drop_constraint("room_cup", type_="foreignkey")
        for column in ("final", "cup_id", "moves"):
            batch.drop_column(column)
    op.drop_column("game_rounds", "moves")
    op.drop_table("cup_seats")
    op.drop_index(op.f("ix_replays_user_id"), table_name="replays")
    op.drop_table("replays")
    op.drop_index(op.f("ix_recovery_codes_user_id"), table_name="recovery_codes")
    op.drop_table("recovery_codes")
    op.drop_table("ranking_consent")
    op.drop_table("cups")
