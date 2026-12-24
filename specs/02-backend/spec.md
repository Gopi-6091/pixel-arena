# Stage 2 — Backend and database

Approved for implementation after the six decisions in [master §8](../../PROJECT_SPEC.md). No blocking questions.

- AC1: A pinned Python environment runs FastAPI with Uvicorn and Pytest. Configuration selects one local SQLite file. No application API routes before Stage 3.
- AC2: Alembic creates all four agreed tables per master §5, with foreign keys enforced on every connection. Only active Free and Premium plans are seeded. Repeated upgrade is safe.
- AC3: New player service validates 3–24 ASCII handle characters, normalizes email (trim and lowercase), retains optional phone formatting and always creates an active Free player. Case-only duplicates fail in SQLite. Public results exclude secrets.
- AC4: Only Argon2id hashes persist. Verification accepts matching samples and rejects mismatches. First admin requires an interactive hidden confirmation and cannot be bootstrapped twice.
- AC5: Reproducible tests, manual smoke checks and local reviewed commit. No frontend changes, live sessions, audit writes, recovery, API integration or deployment.

Assumptions: passwords are 15–128 characters without trimming; phone accepts optional + and 7–15 digits. Admin uses Free to satisfy the plan relationship. Use synthetic addresses including example.test without DNS checks.
