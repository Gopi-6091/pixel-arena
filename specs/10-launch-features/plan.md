# Design
Extend the single SQLite database with Alembic. Use immediate transactions for code redemption, replay pruning, series scores and bracket progress. Reuse private sessions, move validation, deadlines and mutual rematches for cups. Record actual move order, never infer historical play. Keep result rows for pair totals; prune replay copies independently. Expose only explicit authenticated API views except recovery redemption. Add accessible React routes and an isolated TLS Compose override using an external certificate directory. Check fresh/upgrade schema, API authorization, full bracket and regression suites, browser flows and verified TLS.

## Failure handling
- A failed readiness check rolls back game starts and session changes. Withdraw readiness before a pairing starts. Lobbies expire after ten minutes; full brackets have a two-hour cap. The organizer can cancel before a title is awarded. Active match abandonment never awards a title.
- Private records keep their two account-linked result rows for lifetime totals. A replay is an independent copy per participant so pruning one player's history does not prune a rival's history.
- A recoverable account must already have generated codes. Code generation requires a session and password; redemption does not require login. A successful password reset by either route revokes all backup codes.
- Wi-Fi uses its own Docker project and cookie. Publish only the chosen private IPv4 interface on port 8443. Never automatically trust the temporary CA on the host or another device.

## Final reporting pass
Keep the existing verification workflow. Expose the nine private-match, recovery, history and cup API tests already in Pytest as individually searchable report rows, without counting them as additional tests. Verify filtering and reset against the regenerated snapshot at both widths in all three engines.
