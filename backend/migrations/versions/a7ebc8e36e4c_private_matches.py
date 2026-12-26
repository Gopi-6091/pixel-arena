"""private_matches

Revision ID: a7ebc8e36e4c
Revises: 83f61ca3049e
Create Date: 2026-12-26 14:12:21.311520

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "a7ebc8e36e4c"
down_revision: Union[str, Sequence[str], None] = "83f61ca3049e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        "private_results",
        sa.Column("room_id", sa.String(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("user_id", sa.Integer(), nullable=False),
        sa.Column("outcome", sa.String(), nullable=False),
        sa.ForeignKeyConstraint(
            ["user_id"],
            ["users.user_id"],
        ),
        sa.PrimaryKeyConstraint("room_id", "number", "user_id"),
    )
    op.create_index(
        op.f("ix_private_results_user_id"), "private_results", ["user_id"], unique=False
    )
    op.create_table(
        "private_rooms",
        sa.Column("room_id", sa.String(), nullable=False),
        sa.Column("invite_hash", sa.String(), nullable=True),
        sa.Column("host", sa.String(), nullable=False),
        sa.Column("guest", sa.String(), nullable=True),
        sa.Column("host_seen", sa.DateTime(), nullable=False),
        sa.Column("guest_seen", sa.DateTime(), nullable=True),
        sa.Column("expires", sa.DateTime(), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("board", sa.String(), nullable=False),
        sa.Column("vote", sa.String(), nullable=True),
        sa.ForeignKeyConstraint(
            ["guest"],
            ["login_sessions.session_id"],
        ),
        sa.ForeignKeyConstraint(
            ["host"],
            ["login_sessions.session_id"],
        ),
        sa.PrimaryKeyConstraint("room_id"),
        sa.UniqueConstraint("invite_hash"),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table("private_rooms")
    op.drop_index(op.f("ix_private_results_user_id"), table_name="private_results")
    op.drop_table("private_results")
