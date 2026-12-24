# Stage 1 design and validation

[Requirements](spec.md) · [Checklist](tasks.md)

## Design

Scaffold only frontend/ with Vite's React JavaScript template under supported Node LTS. Use npm and commit package-lock.json. Use Lucide icons, local pixel typography, plain CSS, React Router for browser history and Vitest with React Testing Library and jsdom for user-visible behavior. No API proxy or server dependency yet.

| Route | Behavior |
| --- | --- |
| /login | Entry from /; show a sample success or generic failure, with separate player/admin preview actions. |
| /register | Validate sample input; success returns to login with a demo notice, failure stays on the form. No role or plan fields. |
| /dashboard | Show synthetic player and plan; link to profile and a single Board games tile. |
| /profile | Use the same player fixture; omit absent phone. |
| /admin | Search, filter, add a fixture, toggle plan and status in memory. Present synthetic directory and session history; label duration as session time, not gameplay. |
| /game | Show a coming-soon panel and return link, no game logic. |

Use a shared shell with persistent demo notice, navigation and exit. Unknown routes offer a return to login. Use a dark arcade palette, original geometric motifs, high-contrast focus rings and stacked cards on narrow screens.

Keep fixtures separate from page components. Reuse labeled fields, inline errors and status announcements. Offer blank, malformed and valid sample values and a masked password preset with registration confirmation; do not accept arbitrary credentials. Prevent native submission, keep only selection state in component memory and clear it on exit/unmount. Do not use query parameters, storage, cookies, analytics or credential logs. Never infer access rights from preview choices. Remove preview controls at integration.

Keep validation and recovery messages local to each form. Show registration success only on the next login screen, never in browser history. Label role shortcuts as previews that grant no access.

## Validation protocol

1. From frontend/ run npm ci against the committed-ready lockfile, then npm run dev. Open the printed local URL. Visit and reload each route, test back/forward, unknown path and exit (AC1, AC3).
2. Run npm test with a single-run Vitest script. Cover empty/invalid/valid samples, optional phone, simulated failures, dashboard links, demo notices and state reset (AC2–AC4).
3. Inspect browser Network, console and storage before and after both form flows and reload. Expect only development assets/tooling, no submitted values or account requests (AC4).
4. Repeat the walkthrough at 375 and 1280 CSS pixels, including keyboard-only form correction, focus order and admin records (AC5).
5. Run npm run build. Record commands, outcomes, viewport observations and defects in the checklist. Fix failures and rerun affected checks before diff review and commit (AC6).
