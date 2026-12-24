import os
from pathlib import Path

from sqlalchemy import URL, create_engine, event

ROOT = Path(__file__).resolve().parents[1]


def make_engine():
    path = ROOT / os.environ.get("PIXEL_ARENA_DB", "pixel-arena.sqlite3")
    engine = create_engine(
        URL.create("sqlite", database=str(path)),
        hide_parameters=True,
    )

    @event.listens_for(engine, "connect")
    def enforce_foreign_keys(connection, _):
        # SQLite ignores this pragma inside an open transaction.
        connection.isolation_level = None
        connection.execute("PRAGMA foreign_keys=ON")

    @event.listens_for(engine, "begin")
    def begin(connection):
        # Take the writer lock before checking for an existing administrator.
        immediate = connection.get_execution_options().get("immediate", False)
        connection.exec_driver_sql("BEGIN IMMEDIATE" if immediate else "BEGIN")

    return engine
