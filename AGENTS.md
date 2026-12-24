# Working agreement

Before editing, read [PROJECT_SPEC.md](PROJECT_SPEC.md) in full, then the active stage's spec, plan and tasks under specs/. Start with [Stage 1](specs/01-frontend/spec.md). The master specification controls scope. Record decisions and resolve conflicting or ambiguous requirements before coding.

## One stage at a time

1. Specify outcomes, exclusions, assumptions, open questions and measurable acceptance criteria.
2. Plan the design and checks. Break work into ordered, traceable tasks.
3. Implement only the approved stage. Create files and install dependencies only as needed. Commit the frontend lockfile and pin backend dependencies.
4. Validate with automated tests, relevant builds and manual acceptance checks. Record commands, actual results, failures and unrun checks. Check off only verified tasks.
5. Review status and the staged diff for scope, secrets and generated files. Fix blockers, revalidate, then commit the validated stage locally. Stop for review before advancing.

## Boundaries

- Keep React/JavaScript and Vite separate from one FastAPI backend, services, SQLAlchemy and one SQLite database. Document JSON APIs under /api. Use the Vite development proxy during integration. Use Alembic migrations, enforced foreign keys, parameterized ORM operations and backend validation.
- Synthetic data only. Stage 1 is a labeled preview, never credential collection or access control. No real payments or third-party credentials.
- Never store, display, log or return plaintext passwords. Persist only Argon2id hashes; never expose hashes, even to admins. Exclude secrets, tokens, local databases, environment files, dependencies and virtual environments from Git. Commit only a safe .env.example when configuration is introduced.
- Authenticate and authorize every protected operation on the server. Public registration creates only Free players, regardless of supplied privileges. Bootstrap the first admin via hidden CLI prompt. Allowlist edits and response fields.
- Follow master sections 5–6 for opaque cookie sessions, hashed tokens, expiry, revocation, CSRF, restricted origins, throttling and single-use recovery. Keep logs free of credentials and unnecessary personal data.
- Local educational MVP only. Deployment requires separate security/privacy review, HTTPS, backups, monitoring and verified recovery delivery.
