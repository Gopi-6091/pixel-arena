# Stage 10 acceptance record

- [x] 1. Opt-in HTTPS verified with two isolated clients on loopback. Default Compose still binds 127.0.0.1 only.
- [x] 2. Confirm, rotate and redeem backup codes; invalidate pending reset links, all sessions and previously issued codes. Reject suspended users.
- [x] 3. Alternate turns, honor draws and mutual rematches, stop at two wins. Only participants receive their pair totals.
- [x] 4. Record actual solo and private move order. A 31-round test returned the newest 30; no prior board was reconstructed.
- [x] 5. Four distinct accounts, two semifinals, final, one champion. Reject unauthorized actions, allow readiness withdrawal, verify opt-in and removal.
- [x] 6. Local regression, keyboard/touch simulation, reflow, documentation and diff checks.
- [ ] Physical Wi-Fi and VoiceOver checks below are not covered by browser automation.

## Local results

- Fresh disposable SQLite: Alembic upgrade, check, downgrade one revision and re-upgrade passed. Backed up the existing Docker database outside Git and checked integrity before migrating. Running API reports e180528f6c3b. No default volume reset.
- `backend/.venv/bin/python backend/verify.py`: 80/80 report checks, including the suite summaries (42 Pytest, 17 Vitest), Vite build and existing Chromium/Firefox/WebKit scenarios at 375 and 1280 px. `node frontend/browser/report.mjs`: six layouts passed. Do not add the report rows to the suite counts.
- `node frontend/browser/private.mjs`: private invitation, refresh, win, swapped rematch and leave passed in Chromium, Firefox and WebKit; Chromium additionally simulated a disconnect. `node frontend/browser/league.mjs`: a complete knockout in four Chromium contexts passed, including parallel semifinals, keyboard Enter, simulated tap, focus after rematch, opt-in/out, 200% CSS zoom, 320px replay and recovery. Inspected the cup and recovery forms at 375px. No physical touch or screen-reader claim.
- `./scripts/wifi.sh 127.0.0.1` and `python3 scripts/check-https.py`: strict certificate chain and IP verified, wrong Origin 403, secure host-only cookie, two accounts, join, synchronized move, logout and 401 after logout. Wildcard bind rejected. Stopped the separate TLS project. No trust store changes.
- `node frontend/browser/compose.mjs --scan`: five Docker checks including restore; Trivy returned zero High/Critical package findings in both tested images. This is not a production security review. No hosted Actions or deployment.
- Ruff on application, tests and the new migration passed after import/typing cleanup. A full migration-directory lint also flagged five historical typing/import issues in the unmodified Stage 8 migration. No historical migration rewrite.

## Failures corrected during verification

A replay assertion included an impossible move after victory. Fixed the expected sequence. Strict TLS rejected a certificate lacking authority key identification; added explicit key IDs and strict revalidation. The consent checkbox did not reflect a click immediately; now it updates while saving and rolls back on failure. A repeated test incorrectly matched another champion: scope the check to the signed-in test player. The first verification report was 79/80 because a mock lacked the roster; fixed the fixture and guarded the invitation state before rerunning.

## Reproduce the new browser checks

From the repository root with Chromium installed and port 18081 free, use a new disposable project, not the primary data volume:

    export ARENA_PORT=18081
    project="arena-league-test-$(date +%s)"
    docker compose -p "$project" up --build -d --wait
    node frontend/browser/private.mjs
    node frontend/browser/league.mjs
    docker compose -p "$project" down -v
    unset ARENA_PORT

## Remaining real-device acceptance

Use the [trusted Wi-Fi guide](../../docs/guide.md#optional-trusted-wi-fi). Verify the CA fingerprint independently, join from another physical device, complete a series, reconnect after disabling Wi-Fi briefly, and remove trust afterward. With VoiceOver, confirm that turn changes, winning result, focused first cell after rematch, current replay cell and ranking preference are understandable without sight. Do not claim physical-device compatibility or accessibility certification before this review.

## Final report update
The original 80-row run above predates the reporting pass. The regenerated [local report](../../frontend/report.html) now shows nine additional, previously bundled API outcomes for private rooms, cups, recovery and replays. No additional tests are implied by the row count.

- `backend/.venv/bin/python backend/verify.py`: 89/89 rows passed, including 42 Pytest and 17 Vitest tests within the suite summaries and a successful production build.
- `node frontend/browser/report.mjs`: API filtering, knockout search and reset passed in Chromium, WebKit and Firefox at 375 and 1280 px. A separate Chromium check blocked the snapshot and confirmed the missing-results message without a JavaScript exception.
