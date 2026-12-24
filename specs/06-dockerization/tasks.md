# Stage 6 checklist

[Requirements](spec.md) · [Design](plan.md)

- [x] T01 Record local defaults and explicitly defer unresolved GitHub choices (AC1–5).
- [x] T02 Check engine availability, selected ports and native baseline; define build exclusions (AC1, AC4).
- [x] T03 Build API image; verify migrations, non-root writes, restart and failure behavior (AC1, AC3).
- [x] T04 Build frontend image and verify proxy, deep links, API errors and cookie flow (AC2).
- [x] T05 Wire Compose networking, storage, readiness and configuration; test clean startup (AC1–3).
- [x] T06 Exercise account, gameplay, admin and session scenarios; verify backup/restore and image contents (AC3–5).
- [x] T07 Reproduce from clean checkout, document commands and results, review and checkpoint locally (AC4–5).
- [ ] T08 Review GitHub destination and CI scope separately before any external changes.

## Baseline, 24 December 2026

Local main fast-forwarded from 0debbf5 to b7a7ec1; identical to Stage 5. Docker CLI 28.4.0 and Compose v2.39.4-desktop.1 installed on ARM64. Docker daemon unreachable during inspection. No Git remote; GitHub CLI not signed in. No container builds or deployment tests run. Stage 5 results are not Docker evidence.

## Local verification · 24 December 2026

- Started Docker Desktop after the initial daemon connection failure. Engine 28.4.0, Compose v2.39.4, linux/arm64. Port 8080 free. Native baseline: 33 Pytest, 13 Vitest and production build passed.
- docker compose config -q and docker compose up -d --build --wait passed. Both services healthy. Browser showed Login at 127.0.0.1:8080; curl /api/health returned 200 OK. Only the web service published a loopback port. API UID 10001, web UID 101. Inspected /srv contents and build allowlists; no local data, credentials or dependencies copied from the host.
- docker compose exec -T api alembic current reported 83f61ca3049e. Alembic check passed. SQLite integrity_check returned ok; no foreign key violations. Native database checksum unchanged. A disposable run with an invalid database directory exited 1 before Uvicorn started (expected). A temporary database and pseudo-terminal verified the hidden bootstrap prompts; noninteractive input was rejected.
- node frontend/browser/compose.mjs passed five checkpoints twice, including a clean staging-index export: routing and registration (401/403/404 as expected), Chromium deep links and cookie isolation, older login rejection and revocation, solo play and logout, admin history, container recreation and restoration to another volume. Both account and score survived. Backup used the populated Stage 5 schema; no new schema revision was needed. Temporary Compose projects and volumes were removed.
- Clean export: installed pinned Python dependencies and npm ci (nonblocking fsevents script warning); backend/.venv/bin/python backend/verify.py passed 80/80 including the production build, 33 Pytest and 13 Vitest tests. node frontend/browser/report.mjs passed all six native configurations. Ruff passed. Docker browser coverage was Chromium only.
- No AMD64 run, remote CI, GitHub publication or public deployment. T08 remains a separate discussion. The native report snapshot is not Docker evidence.

## Pre-merge image scan

24 December 2026, Linux ARM64. Docker Scout CLI required sign-in; its original Critical ratings could not be independently confirmed. Trivy 0.77.0 scanned Docker image archives using the same vulnerability database (updated 07:22 UTC) before and after. No severity or fix-availability filters. Counts are package findings, not unique CVEs.

| Runtime | Original ID | Original Critical / High / other | Updated ID | Updated Critical / High / other |
| --- | --- | --- | --- | --- |
| API | 055b8780fee8 | 0 / 58 / 164 | 0d3a5f04eb85 | 0 / 0 / 0 |
| Web | cf8c4ca6af4b | 0 / 9 / 10 | 3d6e6c5066ac | 0 / 0 / 0 |

- API: replaced Debian slim with updated Alpine 3.24 (Python 3.14.11, SQLite 3.54.1), isolated pip and its vendored libraries in the build stage. Trivy checked 34 OS packages and Python dependencies.
- Web: slim Nginx with BusyBox 1.37.0-r35 and zlib 1.4-r0. Trivy checked 21 OS packages.
- Reproduce for each running service: save its image with `docker save -o image.tar IMAGE_NAME` in a temporary directory outside Git. Run `docker run --rm -v "$PWD/image.tar:/image.tar:ro" aquasec/trivy:0.77.0 image --scanners vuln --input /image.tar`. Later databases may differ. This is a known-package check, not evidence that the app is free of security defects.
- Ran python -m pytest inside the rebuilt API with read-only tests: 33 passed. node frontend/browser/compose.mjs passed all five checkpoints including recreation and restore. During replacement the previous image ID was no longer listed after retagging; docker compose up -d --no-build --force-recreate --wait started the scanned images using the existing volume. Both healthy, proxied health OK, Alembic check clean, SQLite integrity OK and foreign_key_check empty.
