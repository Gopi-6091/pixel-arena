# Stage 5 design proposal

[Requirements](spec.md) · [Checklist](tasks.md)

1. Keep one FastAPI backend and SQLite database. Use Alembic to support the game_start session end reason, deterministic login ordering and account-linked solo rounds. Preserve Stage 4 records. Derive totals from completed rounds, not client-supplied results.
2. Document proposed JSON operations under /api for starting rounds, submitting moves and reading own statistics. Enforce session, role, ownership and mutation origin on the server. Order active sessions by sign-in, never last activity. Serialize start with revocation; reject stale starts without changing other sessions.
3. Validate turns and legal moves on the server, compute computer moves and terminal results, and prevent duplicate scoring. Keep local two-player scores in component memory. Reuse the existing expiry handling and Pixel Arena style.
4. Test turn rules, optimal Hard play, concurrent starts, rematches, retries, expiry and account isolation. Exercise both plans, both modes and admin history. Replace placeholder assertions with gameplay checks. Repeat the Stage 4 three-engine, two-width matrix and update the interactive report.
5. Check README setup from a clean environment, pins, lockfile, safe configuration, migrations and final build. Record failures and retests, review the staged diff and commit locally after verification.

## Implementation contract

- POST /api/games/tic-tac-toe/rounds: {mode: solo, difficulty: easy|normal|hard} or {mode: local}. Both Start and Rematch use this action. Only the newest unexpired login may start (409 otherwise), ordered by login time and a unique insertion sequence for ties. End older active sessions as game_start and replace unfinished rounds inside one immediate transaction.
- POST /api/games/tic-tac-toe/rounds/{round_id}/moves: {cell: 0..8 row-major, ply: current occupied count}. Server derives the mark, computer response, result and winning cells. Return 404 for wrong session or missing round, 409 for stale or illegal moves. Responses include board, round ID, result, winning line and solo totals. A lost response can be recovered by starting another round; no resume UI.
- GET /api/games/tic-tac-toe/stats: own combined solo wins, draws and losses. Store round ID, session foreign key, nullable difficulty (null means local), board and result. Join through the session to identify the account. Delete completed local boards; local scores live only in React. Unfinished boards never count and are discarded at the next start.
