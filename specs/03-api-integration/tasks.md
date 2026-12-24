# Stage 3 checklist

[Requirements](spec.md) · [Plan](plan.md) · [Master API contract](../../PROJECT_SPEC.md#6-api-contract-initial)

- [x] T01 Verify Stage 2 baseline, pin additional dependencies, migrate setup tokens and test both migration paths (AC1, AC6).
- [x] T02 Implement cookie sessions, role checks, expiry, origin checks, throttling and safe error handling (AC3–4).
- [x] T03 Implement health, registration, login, profile, logout and games endpoints (AC1–3).
- [x] T04 Implement admin operations, transactional audit, session history and setup/reset lifecycle (AC4–6).
- [x] T05 Configure Vite proxy and replace presets with registration, login, setup, player and protected placeholder flows (AC1–4, AC6).
- [x] T06 Connect Players, Sessions and Audit log tabs and verify responsive keyboard navigation (AC5–6).
- [x] T07 Verify all 14 OpenAPI operations, run suites/build and two-browser walkthrough, record evidence and fix defects (AC1–7).
- [x] T08 Update run instructions, review staged diff for scope and secrets, commit locally and stop for review (AC7).

## Evidence

2026-12-22 · macOS, Python 3.13, Node 24, Chromium.

- AC1, AC6: Stage 2 baseline 19 tests passed. Migrated both empty and Stage 2 databases with Alembic. Local alembic current: 658264ce5015; alembic check: no drift. Clean venv installation from requirements.txt and pip check passed.
- AC1–6: python -m pytest -q passed 23/23. Includes OpenAPI operation count and security, directory permissions, duplicate and invalid input, origin and throttling, multi-session revocation, audit, link replacement/reuse and expiry boundaries. Initial expiry test used local instead of UTC time; switched to the service clock and reran. Switched to httpx2 after TestClient deprecation warning. Ruff check clean after import, test and migration formatting fixes.
- AC1–6: python demo.py ran 22 live HTTP requests against a disposable DB, including 201 registration, 409 duplicate, 403 admin denial, Premium change reflected in profile, 401 after suspension and logout, successful reset then 422 replay. Manually executed GET /api/health in Swagger (200 OK), verified Vite proxy and inspected login and admin views.
- AC2–7: npm test passed 6/6. npm run browser built production assets and passed 375×800 and 1280×800, including keyboard login, two player contexts, admin changes, setup, history, logout, storage and console checks. Initial second dev server conflicted with existing Vite; used isolated Vite preview instead. Fixed stale rows on tab switch, added regression coverage, reviewed both widths and widened mobile player details. Rerun passed.
- AC7: No physical devices, non-Chromium browsers, deployment or Stage 4 matrix run. Local only; no verified delivery or playable game.
- Reviewed staged diff and scope; git diff --cached --check passed. Confirmed database, environment and build outputs ignored. No secrets staged.
- Review follow-up: verified all 23 sanitized replay cases through Vite and directly from the offline HTML file, including PUT 405 versus PATCH 200.
