# Stage 8 checks
- [x] 1. Migrate and implement invite lifecycle.
- [x] 2. Validate turns, stale actions and rematches.
- [x] 3. Check reconnect, expiry and session boundaries.
- [x] 4. Verify scoring and two-browser UI, run regression checks and review diff.

## Local evidence
- Backend: `cd backend && .venv/bin/python -m pytest -q` — 36 passed, including migration/schema checks, stale session rejection, invitation expiry and reuse, duplicate move rejection, win/draw totals, rematches and timeout without login renewal.
- Frontend: `cd frontend && npm test && npm run build` — 13 passed; production build succeeded. Used Homebrew Node 24 because the default Node 26 binary lacked its simdjson library.
- From root: `ARENA_PORT=18081 docker compose -p stage8test up --build -d --wait`, then `node frontend/browser/private.mjs` — passed in two Chromium contexts, including link through login, mid-round reload, win, rematch, 375px layout and leave. Disposable project removed with `ARENA_PORT=18081 docker compose -p stage8test down -v`.
- Started Docker Desktop and ran `docker compose up --build -d --wait` — both services healthy; GET /api/health on port 8080 returned OK.
- Not run: Firefox/WebKit private matches, image rescan or hosted CI. No publication.
