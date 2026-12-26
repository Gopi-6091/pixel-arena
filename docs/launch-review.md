# Pixel Arena · Stage 9 pre-launch review

**Historical assessment.** [Stage 10](../specs/10-launch-features/tasks.md) adds opt-in trusted Wi-Fi, backup-code recovery, rivalries and cups. Public internet play remains out of scope.

**Decision: show the local build and portfolio. Do not launch a public game service.** The demo can prove that two accounts finish a match, recover from a disconnect and swap turns without losing the score. It cannot bring a remote friend into a match. That distinction belongs in the first sentence of any pitch.

**Suggested pitch:** “Play Tic-Tac-Toe against the computer or a friend on one computer. See how Pixel Arena checks turns, saves results and handles a rematch.”

## Why would a player choose it?

[Papergames](https://papergames.io/en/tic-tac-toe) advertises account-free friend links, random opponents, tournaments and 5×5 play. [CrazyGames](https://www.crazygames.com/game/tic-tac-toe) offers computer, local and online opponents. These are product-page comparisons, not measured user preferences.

Pixel Arena asks for an account before the first move. Its friend flow asks for **two** accounts and browser profiles on one machine. Passing the device is easier. Saved private results and alternating starts help, but aggregate totals cannot answer “Who is ahead between us?” That is the most promising gap to test. More themes or a global leaderboard would not remove the current friction.

For a reviewer, the strongest evidence is a real failure case: submit the winning move twice, record one win. Pair that with the reconnect demo. Lead with the [64-second film](Pixel-Arena-Walkthrough.mp4), then use the [slides](Pixel-Arena-Walkthrough.pdf) for the engineering story. Both cover Stages 1–8; [Stage 9](../specs/09-demo-readiness/tasks.md) has separate results. The repository is private, so send approved files directly rather than promising access through a private link.

## Release priorities

| Priority | Problem and consequence | Decision / acceptance test |
| --- | --- | --- |
| Demo · first impression | Visitors met a login form before seeing the game. | Stage 9: root shows a non-playable example, three modes and the local limit. No protected requests. Login still required. |
| Demo · invitation | Refreshing hid the code and forced the host to leave. | Stage 9: replace it in place. Old codes and stale tabs must fail; a joined game cannot be replaced. |
| Demo · trust | A silent opponent looked like a slow player until the room vanished. | Stage 9: show time remaining after 15 seconds without contact. Reconnect clears the warning. Five minutes closes the room without scoring an unfinished game. |
| Demo · regression | The private browser scenario was outside the hosted workflow. | Stage 9: add a disposable Chromium run. Confirm a hosted pass after an authorized push; local results are not hosted results. |
| Next · rivalry | No head-to-head record or series winner. | Prototype a first-to-two-wins series with alternating starts, draws replayed and mutual rematches. Keep unfinished games unscored. Show pair results only to participants. Decide retention before storing history. |
| Next · accessibility | Browser widths do not prove assistive technology or touch usability. | Check a full private match with keyboard and VoiceOver. Verify turn announcements, focus after rematch, zoom and contrast. Test physical devices before claiming mobile support. |
| Later · value | Free and Premium offer the same game. | Do not market a paid tier. Keep them as admin examples until there is a tested benefit. Defer public matchmaking, chat and rankings: they add moderation and fairness work. |

## What still blocks public play

- **Reach:** Loopback links point to the recipient’s own computer. Design HTTPS hosting and test joining from a second physical device before advertising online play.
- **Account safety:** Replace demo admin-delivered recovery with verified delivery. Review privacy, optional phone collection, data deletion, retention and abuse handling. Keep synthetic data until reviewed.
- **Operations:** Prove backups and restore on the intended host, monitoring, rollback and current image checks. Measure concurrent room polling and SQLite write contention before promising capacity. Stage 6 scans are historical.
- **Evidence:** No customer conversion, retention or demand data exists here. Do not claim traction, security certification or production readiness.

## Next decision: are rivalries worth building?

Proposed moderated test, not a completed study: ask five pairs to use synthetic accounts. Can four pairs identify the same-computer limit unaided, finish a private round and explain whose turn starts next? Record time to first move and where assistance was needed, without account identifiers. Ask whether they would choose a series or just pass the device. If joining is the main obstacle, fix that before building a permanent rivalry history.
