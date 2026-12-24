# Stage 1 — Frontend prototype

Approved for implementation · [Master §8](../../PROJECT_SPEC.md) · [Plan](plan.md) · [Tasks](tasks.md)

A reviewer can explore the player and administrator experiences without creating an account or supplying credentials. All screens identify the experience as a demo, not real authentication.

## Acceptance criteria

| ID | Observable result |
| --- | --- |
| AC1 | Run the React + Vite JavaScript UI locally. Login, Registration, player dashboard, profile, admin dashboard and game placeholder render through navigation and direct URLs. |
| AC2 | Login and Registration show labeled fields and expected validation. Empty required values and malformed registration email show actionable field errors; an omitted phone does not block success. A synthetic example shows success and a separately selectable error shows failure without creating an account. |
| AC3 | Preview both sample dashboards. Player navigation reaches a matching synthetic profile (username, email, optional phone, plan) and a non-playable game placeholder. Admin shows dummy player and session records. Exit returns to Login. |
| AC4 | Demo labels remain visible. Role preview is explicitly not security. No credential collection, password display, persistence, logging, form transmission, real backend or database. Reload clears transient form state. |
| AC5 | Reusable forms and navigation share an original gaming style. At phone and desktop widths, text, controls, feedback and records remain readable and reachable without page-level horizontal scrolling. Keyboard navigation and browser history work. |
| AC6 | Frontend automated checks and npm run build succeed. Record local walkthrough results, review changes, commit after validation and stop for review. |

## Decisions and assumptions

- AC1/AC5: Pixel Arena, English, purple/pink retro pixel art. Open login directly. No landing page.
- AC2: Email or username samples; registration adds optional phone and simulated password confirmation. Use presets only. Forgot password explains the future flow.
- AC3: Welcome, current plan, profile link and logout. One Tic-Tac-Toe tile under a Board games category; both plans welcome.
- AC3/AC4: Admin can search, filter, add a sample player, switch plans and suspend/reactivate. Reload discards changes. Direct URLs remain public.
- No blocking questions. Real authentication and recovery wait for integration; gameplay waits for Stage 5.
