# Stage 5 checklist

[Requirements](spec.md) · [Design](plan.md)

- [x] T01 Confirm proposed defaults and document API and schema details (AC1–4).
- [x] T02 Migrate and verify fresh and existing databases (AC3–4).
- [x] T03 Implement and test game rules and three computer levels (AC2).
- [x] T04 Implement protected start, revocation, moves and statistics (AC1–4).
- [x] T05 Build mode selection, board, score display and rematch UI (AC1–3).
- [x] T06 Verify account isolation, multi-device behavior, admin history and browser matrix (AC1–5).
- [x] T07 Reproduce setup and build, update report and README, review and commit (AC5).

## Evidence

- Clean staged export: Python 3.13 venv, pip install -r requirements.txt, pip check, alembic upgrade head, alembic check, python -m pytest -q (31 passed), python demo.py and npm ci succeeded. npm warned about fsevents install scripts; build unaffected. Clean export browser run was interrupted before its result was collected.
- Local Stage 4 upgrade to 83f61ca3049e passed Alembic check and SQLite foreign_key_check. A migration test preserves two same-time sessions. Health returned OK, OpenAPI listed 17 operations and anonymous stats returned 401.
- Ruff flagged a test loop closure; bound replies per iteration. uvx ruff check app tests migrations verify.py demo.py passed.
- backend/.venv/bin/python backend/verify.py: 78/78 report rows passed (31 backend tests, 10 frontend tests, production build, 9 API cases included in pytest, 66 browser checkpoints). node frontend/browser/report.mjs verified all six combinations offline.
- Chromium, Firefox and WebKit at 375 and 1280 px covered registration, local keyboard/touch win and rematch, all solo levels, score persistence, device ordering, admin history and expiry. Visually reviewed mobile win and desktop setup. No physical-device or production testing. Staged scope and ignored local data reviewed.

## Additional QA · 2026-12-23

- After checkpoint f3ce667, independent rules verification compared 5,478 reachable boards, 16,167 local and 25,893 solo transitions. Hard was optimal at all 2,097 computer turns. The independent oracle was a one-off check, not part of the committed suite.
- Added API scenarios for concurrent winning moves (200 and 409, one win), rematch and idle expiry mid-round. Added UI tests for retry, focus, duplicate input, 401 cleanup and delayed setup errors. A delayed 503 produced a stale alert after a successful round start (12 passed, 1 failed). Separating action errors from unavailable statistics fixed it (13 passed).
- Repeated the interrupted clean-install check from a fresh index export. Python 3.13 venv, pinned requirements, pip check, Alembic upgrade/check and npm ci succeeded. Both the working tree and clean export passed backend/verify.py (80/80: 33 Pytest, 13 Vitest, build, 11 included API cases and 66 browser checkpoints) and node frontend/browser/report.mjs (6/6). Ruff and Prettier checks passed. See the [test report](../../docs/Pixel-Arena-Testing.docx).
