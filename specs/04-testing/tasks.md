# Stage 4 checklist

[Requirements](spec.md) · [Plan](plan.md)

- [x] T01 Record baseline and map existing tests to AC1–6.
- [x] T02 Verify registration, permissions, origins, limits and safe responses (AC1).
- [x] T03 Implement automatic expiry return to Login and verify timing, multiple tabs and devices (AC2).
- [x] T04 Verify provisioning, recovery, revocation, durations and audit entries (AC2–3).
- [x] T05 Run automated and manual browser matrix (AC4).
- [x] T06 Produce sanitized interactive report and reconcile with this checklist (AC5).
- [x] T07 Resolve blockers, rerun suites/build, record evidence, review diff and commit (AC6).

## Manual matrix

| Browser engine | 375 px | 1280 px |
| --- | --- | --- |
| Chromium | Pass · 8/8 | Pass · 8/8 |
| WebKit | Pass · 8/8 | Pass · 8/8 |
| Firefox | Pass · 8/8 | Pass · 8/8 |

## Evidence

2026-12-22 · macOS, Python 3.13, Node 24, Playwright Chromium, WebKit and Firefox. Only synthetic, disposable accounts were used.

[Interactive report](../../frontend/report.html) · **57/57 report rows passed; 0 failed; 0 not run.** This comprises three suite/build summaries, six API scenarios within Pytest and 48 browser checkpoints (eight per matrix cell). These are not 57 independent unit tests.

| Scope | Expected | Actual |
| --- | --- | --- |
| T01 baseline | Stage 3 tests green | Backend python -m pytest -q: 23 passed; frontend npm test: 6 passed |
| T02 access and validation | Free only, no privileged edits, no sensitive output, enforce roles, origin and limits | 14 operations checked; invalid 422, duplicate 409, unauthenticated 401, denied 403, throttled 429; response allowlists passed |
| T03 deadlines | Passive checks do not renew, activity respects absolute cap | 1 ms remaining immediately before idle expiry; 401 at and after both deadlines. Second device stayed valid. Earlier timer ignored after newer validation. |
| T04 recovery and history | Single use, no illicit reactivation, capped duration, only committed admin events | Replaced, expired and reused links rejected; suspension and reset revoked sessions. Observed 32 s logout, 900 s expired and two ordered audit events for two edits. |
| T05 browser walkthrough | Registration, keyboard login, role routing, two devices, setup, admin tabs, resume and expiry | All six combinations passed. Session hidden on simulated page hide; restored after valid check. At simulated +901 s returned to Login without input. Back and reload did not restore access. |
| T06 report | Match run totals; show expected vs actual and support filtering offline | 57 rows checked; WebKit + 375 px → 8, automatic expiry → 1, failed → 0, Clear → 57. All six offline checks passed. |
| T07 final verification | Clean suites and production build | 25 Pytest, 9 Vitest passed, Vite build exited 0; Ruff check and format check passed, Alembic reported no drift. |

### Walkthrough and retests

- Installed additional browsers with `npx playwright install firefox webkit` in frontend. Ran `backend/.venv/bin/python backend/verify.py` from the root with isolated browser contexts and controlled clocks. Reviewed the player placeholder, admin controls and signed-out Login layouts manually across all six combinations. Focus ring and actions visible; no page-level overflow. No screenshots included in the deliverables.
- The stale-response test initially used a plain fetch stub as a mock; wrapped it in a one-shot mock and reran successfully. Report inspection caught horizontal overflow from mobile header/filter layout and a Clear action rendering before reset. Constrained the hidden header, used a two-column filter grid and deferred rendering. `node frontend/browser/report.mjs` passed on all six combinations after fixes. Also checked the served report via Vite.
- Reviewed staged scope and sanitized snapshot; no credentials, databases, environment values or browser captures included. The report snapshot is the requested deliverable, not raw runner output.
- Not exercised: physical devices, real-time eight-hour waits, or production deployment. WebKit is not a physical Safari device. No known Stage 4 blockers. Stop for review before gameplay.
