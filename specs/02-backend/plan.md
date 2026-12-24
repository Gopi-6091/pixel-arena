# Design and checks

Use Python 3.13, Pydantic validated inputs and allowlisted outputs, SQLAlchemy declarative models and a single SQLite engine factory shared by Alembic and the app. Use NOCASE on ASCII handles, canonical emails, named constraints, UTC timestamps and hidden SQL parameters. Migrations own schema and seeds. Serialize first-admin creation using SQLite's immediate write transaction. Reject noninteractive password entry.

Run Pytest on isolated migrated files including duplicate, invalid relationship, password and CLI cases. Check migration parity, fresh upgrade and repeat, manual CLI via pseudo-terminal, and Uvicorn startup with empty OpenAPI paths. Review staged files and ignore rules before local commit.
