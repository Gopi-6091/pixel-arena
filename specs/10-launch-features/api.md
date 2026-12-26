# Stage 10 API changes

All routes use JSON. Existing Origin, authentication, role checks, no-store and session rules apply. Mutations require the configured exact Origin. Login and recovery attempts share the existing per-address, per-path throttling policy. Never put codes in logs or URLs.

| Method and path | Request and outcome |
| --- | --- |
| POST /api/auth/recovery-codes | Signed-in user confirms current password. Return five new backup codes once; invalidate the previous set. Incorrect confirmation: 403. |
| POST /api/auth/recover | Public redemption with code and replacement password. Reject unavailable codes with 422. Success invalidates the entire set, outstanding setup/reset links and all account sessions. Does not sign in. |
| GET /api/games/tic-tac-toe/history | Own latest 30 replays, newest first, and lifetime participant-only rivals. Zero-based cell digits in play order, starting with X; UTC played timestamp. |
| GET /api/games/tic-tac-toe/cups | Non-renewing status for the caller’s active or most recent completed bracket plus up to 20 consenting title holders. No invitation in a read response. |
| POST /api/games/tic-tac-toe/cups/create | Organizer takes seat one; return a ten-minute code once. |
| POST /api/games/tic-tac-toe/cups/join | Supply code; reject duplicates and closed cups. The fourth distinct entrant closes admission and starts a two-hour deadline. |
| POST /api/games/tic-tac-toe/cups/ready | Supply cup_id and ready (boolean, defaults true). Both current sessions must opt in. The second confirmation starts a private room with the usual newest-login checks; false withdraws pending readiness. |
| POST /api/games/tic-tac-toe/cups/cancel | Supply cup_id. Organizer only, unfinished cup only. Closes its rooms without awarding a title. |
| POST /api/games/tic-tac-toe/cups/consent | Supply visible (boolean). Opt out by default. Rankings include active opted-in champions only, titles descending then username. |

Private room state also returns opponent username, caller-relative series totals and optional cup phase. The existing rematch route rejects finished series with 409. No client supplies a winner, score, replay or opponent ID. Pair totals derive from paired private_results; bracket progress and titles use cup_seats and cups. The replays table is pruned independently per account. Existing unfinished boards without move order are not reconstructed. Migration e180528f6c3b also adds recovery_codes and ranking_consent.
