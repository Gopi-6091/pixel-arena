# Stage 9 — Local demo and portfolio readiness
[Plan](plan.md) · [Tasks](tasks.md) · [Product review](../../docs/launch-review.md)

Decisions: lead with the game, preview only, keep login required. Showcase the local demo; no public hosting, guest play, publication, paid plan or rivalry scoring. Friend rivalries are the next product hypothesis. No unresolved implementation questions.

1. Root explains the three modes, local limits and sign-in choices without fetching protected data or starting a round. Show the portfolio files in the short README.
2. A waiting host can replace a lost code without leaving. Invalidate the old code immediately. Reject replacement after join or by a different session. Never persist raw codes.
3. Show approximate invitation time remaining and warn after 15 seconds without opponent contact. Preserve five-minute grace and independent authentication expiry. Prevent duplicate sync requests racing user actions from replacing newer UI state.
4. Exercise the first visit, invitation recovery and match in separate browser contexts at desktop and mobile widths. Include the private scenario in CI. Record actual runs separately from hosted evidence.
