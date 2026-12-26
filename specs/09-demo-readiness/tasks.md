# Acceptance record
- [x] 1. Preview, short README and competitive review.
- [x] 2. Invite lifecycle and permissions.
- [x] 3. Presence, grace boundary and session regression tests.
- [x] 4. Browser, build, workflow and final scope review.

## Local evidence
- Node 24: in frontend, `npm test && npm run build` passed 14 tests and the production build. Inspected the preview at 375×800 and 1280×800: no horizontal overflow or API calls. Corrected a missing mint color on the sample O marks.
- In backend, `.venv/bin/python -m pytest -q` passed 37 tests including old-code rejection, unauthorized replacement, stale tabs, countdown reset and timeout without scoring. Initial Ruff run flagged import order and dictionary style. After cleanup, `uvx ruff check app/rooms.py tests/test_api.py` and all 37 tests passed again.
- `ARENA_PORT=18081 docker compose -p arena9check up --build -d --wait` then `node frontend/browser/private.mjs ENGINE` with chromium, firefox and webkit: all three passed with desktop host and 375px guest. Each exercised preview, host refresh and replacement, link through login, guest refresh, win, rematch and leave. Chromium also passed offline warning and reconnect. Removed only the temporary project with `ARENA_PORT=18081 docker compose -p arena9check down -v`.
- `node frontend/browser/compose.mjs`: all five checks passed including recreation and backup restore. Local `docker compose up --build -d --wait` healthy on port 8080. Checked local documentation links and reviewed staged files.
- Not run: hosted Actions, new vulnerability scans, full historical browser matrix, physical devices, assistive technology or user studies. The private CI step is configured, not a hosted result. No public deployment.
