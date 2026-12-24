# Stage 3 — API and integration

Approved for implementation. [Master §§5–8](../../PROJECT_SPEC.md) · [Design](plan.md) · [Checklist](tasks.md)

Connect Pixel Arena to the Stage 2 backend using synthetic accounts only. Replace preset controls and public role shortcuts; preserve the responsive arcade design.

## Acceptance criteria

- AC1: All 14 operations in master §6 have documented JSON schemas, access rules and errors in OpenAPI. Browser requests use the Vite /api proxy.
- AC2: Registration creates only active Free players and returns to Login with a notice, no session. Username or email login routes by server role. Invalid sign-in is generic. Refresh restores a valid profile and plan; logout ends only the current session.
- AC3: Two independent browsers may stay signed in. Enforce 15 minutes idle and 8 hours absolute on the server, including at the exact boundary. Only authenticated activity renews idle time. Viewing the game placeholder leaves other sessions intact.
- AC4: Unauthenticated requests to protected APIs return 401; player requests to admin APIs return 403. Reject untrusted state changes, throttle login and recovery, and exclude secrets from errors, logs, storage and listings.
- AC5: Admin tabs separate Players, Sessions and Audit log. Support search, filters, pagination, pending creation, reset issuance, plan changes and suspension/reactivation for players only. Show local times, session durations (not gameplay) and recorded admin actions.
- AC6: Setup/reset links expire at 15 minutes, work once and supersede older links of the same purpose. Pending players cannot sign in. Suspension and completed reset revoke all sessions; reset cannot reactivate a suspended player.
- AC7: Migrations, automated backend/frontend checks, production frontend build and manual two-browser desktop/mobile checks pass and are recorded before local commit.

## Boundaries and assumptions

No playable game, deployment, payments, verified delivery or real personal data. Forgot password directs synthetic players to the administrator. Only Stage 5 enforces newest-session-only game start and ends older sessions on success. Treat newest as most recently signed in among still-valid sessions, not most recently active. No blocking Stage 3 questions remain.
