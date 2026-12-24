"""Order sign-ins and store authenticated game rounds."""

import sqlalchemy as sa
from alembic import op

revision = "83f61ca3049e"
down_revision = "658264ce5015"


def upgrade():
    op.add_column(
        "login_sessions", sa.Column("login_order", sa.Integer(), nullable=True)
    )
    op.execute("UPDATE login_sessions SET login_order = rowid")
    with op.batch_alter_table("login_sessions") as batch:
        batch.alter_column("login_order", existing_type=sa.Integer(), nullable=False)
        batch.create_unique_constraint("uq_login_order", ["login_order"])
        batch.drop_constraint("valid_reason", type_="check")
        batch.create_check_constraint(
            "valid_reason",
            "end_reason IN ('logout','expired','suspended','reset','game_start')",
        )
    op.create_table(
        "game_rounds",
        sa.Column("round_id", sa.String(), primary_key=True),
        sa.Column(
            "session_id",
            sa.String(),
            sa.ForeignKey("login_sessions.session_id"),
            nullable=False,
        ),
        sa.Column("difficulty", sa.String()),
        sa.Column("board", sa.String(), nullable=False),
        sa.Column("result", sa.String()),
        sa.CheckConstraint(
            "difficulty IN ('easy','normal','hard')", name="valid_difficulty"
        ),
        sa.CheckConstraint("result IN ('X','O','draw')", name="valid_result"),
        sa.CheckConstraint(
            "length(board) = 9 AND board NOT GLOB '*[^XO.]*'", name="valid_board"
        ),
    )
    op.create_index("ix_game_rounds_session_id", "game_rounds", ["session_id"])


def downgrade():
    op.drop_table("game_rounds")
    op.execute(
        "UPDATE login_sessions SET end_reason='logout' WHERE end_reason='game_start'"
    )
    with op.batch_alter_table("login_sessions") as batch:
        batch.drop_constraint("uq_login_order", type_="unique")
        batch.drop_column("login_order")
        batch.drop_constraint("valid_reason", type_="check")
        batch.create_check_constraint(
            "valid_reason", "end_reason IN ('logout','expired','suspended','reset')"
        )
