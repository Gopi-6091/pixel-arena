# Stage 2 checklist

- [x] T01 Pin dependencies and configure app and database (AC1).
- [x] T02 Implement and test migrations, seeds and constraints (AC2).
- [x] T03 Validate accounts and enforce safe player creation and lookup (AC3).
- [x] T04 Implement Argon2id and first-admin CLI (AC4).
- [x] T05 Run automated and manual checks, document results, review and commit (AC5).

## Evidence — 2026-12-22

macOS, Python 3.13.13, SQLite, commands from backend/ with virtual environment active.

- AC1: Reinstalled pins into a second clean venv with `python -m pip install -r requirements.txt`; `python -m pip check` found no broken requirements. `python -m uvicorn app.main:app --port 18423` started and stopped cleanly. GET /openapi.json returned 200, Pixel Arena and empty paths as expected.
- AC2: On a disposable file, `alembic upgrade head` twice, `alembic check`, `alembic downgrade base`, then upgrade succeeded. `alembic current` reported 41019ebed063 (head). Local default upgrade and parity check passed; SQLite reported two active plans, zero users and no foreign key violations.
- AC2–4: `python -m pytest -q` passed 19/19 including all foreign keys, duplicates, defaults, identifier lookup, hashing, invalid inputs, safe outputs, prompt mismatch and concurrent bootstrap. Manual pseudo-terminal run of `python -m app.bootstrap` on a disposable file confirmed echo off for both prompts, no secret output, initial success (exit 0), repeat refused (exit 1) and admin lookup.
- AC5: Initial Ruff check flagged generated imports, annotations and a test dictionary. Corrected and reran `uvx ruff check app tests migrations` and `uvx ruff format --check app tests migrations` (0.17.8): clean; tests also passed after fixes. No frontend changes; frontend build and Stage 3 integration tests not run.
- AC5: Reviewed staged scope and sensitive fields. git diff --cached --check passed; git check-ignore confirmed the local SQLite file and virtual environment are excluded. Only the safe configuration example is staged.
