# Stage 5 — Pixel Arena Tic-Tac-Toe

Approved for implementation. [Master §8](../../PROJECT_SPEC.md) · [Plan](plan.md) · [Tasks](tasks.md)

## Acceptance criteria

- AC1: Signed-in players and admins on Free or Premium can open the game, choose solo or local two-player, start, finish and rematch. The dashboard displays the plan. Direct unauthenticated game and profile requests fail.
- AC2: A keyboard- and touch-operable 3×3 board alternates turns, rejects occupied squares, recognizes all eight winning lines and draws, and locks after completion. Easy chooses a random legal move, Normal wins or blocks when possible, Hard cannot be beaten.
- AC3: Completed solo rounds count exactly once toward the signed-in account’s wins, losses and draws, visible after another login. Local scores survive rematches only, never changing saved statistics.
- AC4: With two active sessions, opening the game or changing options signs neither out. Reject an older session’s Start without side effects. Successful Start or rematch on the newest active session ends older sessions for that account only. Show the reason in admin history.
- AC5: Reproduce fresh installation and upgrade, registration → login → play → logout and admin workflows. Backend tests, frontend tests, browser matrix and production build pass. Document setup, limitations and actual evidence.

## Confirmed defaults

X starts. In solo, the account plays X; local mode uses one account and a guest. Show combined solo totals across difficulties. Leaving or refreshing abandons unfinished rounds without scoring. No online multiplayer, leaderboard, payments or deployment. No blocking questions for planning.
