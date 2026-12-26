# Stage 8 — Private Tic-Tac-Toe
[Plan](plan.md) · [Checks](tasks.md)

1. Two different signed-in accounts on this computer can use a single-use code or fragment link for ten minutes. Both plans supported. No public lobby, LAN or deployment.
2. Host starts as X. Only the correct session can move on the current board. Both players must request a rematch; swap marks each time.
3. Reopen Private in the same browser session within five minutes of losing contact to resume a joined room. Leave, session termination or timeout closes play without awarding unfinished results.
4. Show lifetime private win/draw/loss totals for each account separately from solo. Count each finished round once.

Decisions: one live private room per account. Creating an invitation is not a start; joining and accepting a rematch enforce newest-session rules for both players. Links prefill, never auto-join. No open questions.
