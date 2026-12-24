# Stage 6 — Dockerization

**Validated locally on Linux ARM64.** Baseline: Stage 5 merged locally at b7a7ec1. [Plan](plan.md) · [Tasks](tasks.md)

Goal: a reviewer can run Pixel Arena from a clean checkout with Docker Compose, without installing Node or Python on the host. Keep the existing native workflow available.

## Acceptance criteria

- AC1: One documented Compose command builds and starts the app. A fresh database migrates before traffic; restarting on the same volume works. Migration failure prevents readiness.
- AC2: One loopback URL serves the UI and /api. Direct navigation and refresh work on /login, /dashboard and /game. Unknown API routes return JSON errors, not the SPA. The API is not published separately.
- AC3: Register, sign in, finish a solo game, sign out and recreate the containers without deleting the volume. The same account and score remain. No host database is changed. First-admin bootstrap uses a hidden interactive prompt.
- AC4: The existing tests and build pass. Verify the containerized journey, unauthenticated 401, rejected origin 403, newest-session rule and admin history against the running stack. Images and Git contain no credentials, database, local environment or user data.
- AC5: Document startup, health checks, logs, safe shutdown, backup and restore into a disposable volume. Document supported architectures and distinguish verified from planned platforms.

## Stage 6 decisions and assumptions

Proceed locally using the proposed defaults. GitHub choices remain open, not implied approvals.

1. Source and CI are the proposed next milestone; hosting is separate.
2. Repository owner, name and visibility are undecided. No remote changes.
3. Use two non-root services: compiled web UI with Nginx proxy and one FastAPI worker.
4. Use a new named volume. Never import the developer database automatically.
5. Verify Linux ARM64 on this Mac. Linux AMD64 is deferred to CI.
6. Run local regression and Compose checks now. Propose per-change smoke tests and a release browser matrix later.

Synthetic accounts only. No new features, database engine changes, publishing or deployment.
