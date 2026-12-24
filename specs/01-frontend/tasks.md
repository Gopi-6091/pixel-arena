# Stage 1 implementation checklist

[Acceptance criteria](spec.md) · [Validation protocol](plan.md)

Stage 1 only. Stop for review before Stage 2.

- [x] T01 — Review assumptions, resolve prototype decisions and record choices before coding (AC1–AC5).
- [x] T02 — Scaffold React/Vite JavaScript in frontend/, configure routing and single-run tests, generate lockfile and verify clean install and local startup (AC1, AC6).
- [x] T03 — Build shared demo shell, responsive styling, route map, fallback and exit. Verify direct visits and history (AC1, AC4, AC5).
- [x] T04 — Build reusable Login and Registration controls using samples only. Test required fields, email errors, optional phone, confirmation mismatch, success and failure (AC2, AC4).
- [x] T05 — Add player dashboard, profile and Board games tile and game placeholder. Test matching fixture data and return links (AC3).
- [x] T06 — Add separate admin preview with synthetic players and sessions. Test search, filter, add, plan and status changes, reload reset, both dashboard paths and demo labels (AC3, AC4).
- [x] T07 — Test reload and exit resets; inspect network, storage and console for unintended data handling (AC4).
- [x] T08 — Walk all routes on phone and desktop widths with keyboard checks. Record findings (AC1–AC5).
- [x] T09 — Run automated suite and production build, fix defects and repeat failed checks. Record actual evidence below (AC6).
- [x] T10 — Confirm AC1–AC6, review status and staged diff for scope and secrets, commit validated frontend locally and stop for review. Do not begin Stage 2.

## Evidence

2026-12-22 · macOS, Node 24.24.0, npm 11.21.3, Chromium. Commands from frontend/.

- AC1/AC6: After sandbox restrictions blocked Git and Node, reran with permissions. `npm ci --no-audit --no-fund` installed 95 packages (nonblocking fsevents install-script warning). `npm run dev -- --host 127.0.0.1 --port 5174 --strictPort` served the preview.
- AC2–AC4: `npm test` passed 6/6, including required fields, malformed email, confirmation, omitted phone, simulated failures and success, matching player data, game return, admin edits and exit reset.
- AC1–AC5: `PREVIEW_URL=http://127.0.0.1:5174 npm run browser` passed at 375×800 and 1280×800. Direct visits and reloads, fallback, keyboard login correction, history, registration and admin reset worked. No page overflow, unexpected requests, sample console output, console errors, cookies or web storage observed. Reviewed login screenshots and walked admin search → plan → suspend by keyboard at both sizes; NeonFox showed Premium, Suspended and a focused Reactivate control. Session durations remained readable.
- Fixed stale form notices and clarified public preview access. Initial arrow-key automation timed out; Space/ArrowDown also left the native select blank. Added a named masked option and used keyboard type-ahead. The history assertion initially missed a hidden empty status; checked its DOM content instead. Both widths passed on rerun.
- AC6: `npm run build` passed (2,241 modules). No other browsers or physical devices tested.
- AC6: Reviewed git status and staged diff; only frontend source, tests, configuration, lockfile and documentation included. No secrets or build output found. git diff --cached --check passed.
