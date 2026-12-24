# Stage 4 — Authentication and testing

Approved for implementation · [Master §§5–8](../../PROJECT_SPEC.md) · [Plan](plan.md) · [Checklist](tasks.md)

Verify the integrated Stage 3 application using synthetic accounts and disposable databases. The start page is Login. Keep the existing session policy and separate client navigation checks from server authorization.

## Acceptance criteria

- AC1: Valid registration creates only a Free player. Invalid credentials, duplicates, malformed input and privileged fields yield documented errors. Direct protected API requests without authentication return 401 and players receive 403 for admin operations. Verify origin checks, throttling and response allowlists.
- AC2: Confirm exact 15-minute idle and 8-hour absolute deadlines, renewal on legitimate activity only, independent devices, current-session logout and all-session revocation for suspension or completed reset. An open foreground dashboard automatically clears protected data and returns to /login at expiry without interaction. A resumed tab must revalidate before revealing protected content. Back and refresh must not restore expired access.
- AC3: Verify pending setup, replacement, expiry and single-use recovery; reset never reactivates suspended players. Check admin edits, audit entries and nonnegative session durations capped at effective end time.
- AC4: Complete player and admin walkthroughs at 375 and 1280 CSS pixels on Chromium, WebKit and Firefox (six combinations). Check keyboard navigation, readability and page overflow.
- AC5: Produce an interactive report and Markdown checklist with scenario, browser and width where applicable, expected versus actual status/message, and pass/fail/not-run. No credentials, tokens, cookies, raw request bodies or screenshots in either.
- AC6: Automated checks and production frontend build pass. Record manual outcomes, fixes, retests and remaining issues. Resolve blockers before committing.

No gameplay, newest-device game restrictions, deployment, real accounts or external delivery. Browser engines emulate widths, not physical devices. No outstanding product questions; implementation awaits approval.
