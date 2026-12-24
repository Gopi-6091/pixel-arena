# Stage 4 design and validation

[Requirements](spec.md) · [Checklist](tasks.md)

1. Map existing Pytest, Vitest and Playwright cases to acceptance criteria. Reuse Stage 3 fixtures and temporary databases. Record baseline results and fill missing coverage.
2. Test documented API behavior directly using isolated clients and controlled UTC time. Check before, at and after deadlines. Compare duration and audit results with known fixture events.
3. Replace next-request-only expiry handling with server-provided timing and a client deadline timer. At the deadline hide protected views and check session state without renewing it. Respect valid extensions from another tab; on expiry clear private state and replace history with /login. Recheck on resume and on protected 401. Never let a stale timer log out a newer session. Fail closed on network errors. Document the API timing contract before coding.
4. Run the same UI scenarios in all six engine/width pairs. Manually verify idle redirect without a click, tab resume, back navigation, role routing, keyboard focus, admin tabs and recovery. Use controlled time in tests rather than changing real session policies.
5. Generate a local filterable report from allowlisted test results, not raw logs. Cross-check totals against the checklist, including failures and skipped checks. Run backend tests, frontend tests, browser matrix and production build. Review Git status, staged diff and exclusions; commit locally and stop before Stage 5.

## Timing contract

GET /api/auth/me returns the safe profile plus remaining_ms (server-computed milliseconds to the earlier idle/absolute deadline). Normal navigation renews activity. GET /api/auth/me?renew=false performs the same active-session check without extending it; use only this form for timer and resume checks. Both return 401 on expiry. Mask private content immediately, discard stale replies, and never submit a logout from a timer. Tests control time only in an isolated demo process.
