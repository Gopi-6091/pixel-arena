# Gaming Authentication API — Master Project Specification

Version: 1.13 | Status: Stage 10 trusted-device demo | Development method: Lightweight Markdown SDD

**Historical Stage 1 checkpoint (2026-12-22):** Local commit `9c67327` delivers the Pixel Arena React/Vite preview. See the [verification record](specs/01-frontend/tasks.md) and [run instructions](docs/guide.md#run-the-backend). The forms use presets, role links are public, and admin changes are temporary. The preview does not access backend accounts or sessions.

**Stage 2 (2026-12-22, `1d686a4`):** [Backend verification](specs/02-backend/tasks.md) covers the database, account services and first-admin CLI. This is the baseline for Stage 3.

**Stage 3 (2026-12-22, local main at `9d3cbb3`):** [Integration verification](specs/03-api-integration/tasks.md) covers the 14 API operations and connected UI. The game was a placeholder at that checkpoint.

**Stage 4 (2026-12-22, local main at `0debbf5`):** [Verification evidence](specs/04-testing/tasks.md) and [interactive results](frontend/report.html) cover automatic return to Login and cross-browser checks.

## 1. Objective and scope

Create an original gaming website with a REST API for account registration, authentication, player profiles, gaming plans and administrator account management. This is a local educational MVP for our own website, not a collector of third-party website credentials.

Players register, log in, access a protected gaming dashboard and log out. Administrators use a protected dashboard to manage accounts and inspect login sessions. The MVP includes one original implementation of Tic-Tac-Toe, Free and Premium sample plans, and no real payments.

## 2. Constitution (non-negotiable project rules)

- The specification controls implementation. For every stage: specify, plan, break into tasks, implement, validate, review, commit.
- Do not silently change the architecture or scope. Record decisions and clarify ambiguity before coding.
- Implement one stage at a time; stop after the stage's acceptance criteria are checked.
- Never store, display, log or return plaintext passwords. Store Argon2id hashes only; do not expose hashes even to administrators.
- Never commit the local database, secrets, tokens, environment files, dependency directories or virtual environments. Commit a safe .env.example.
- Use synthetic users only in development and testing. No real personal data is needed.
- Every protected API must check authentication and authorization on the server. Public registration always sets role=player and the default plan; ignore or reject privileged fields supplied by clients.
- Validate inputs on the backend even when the frontend also validates them. Use parameterized ORM operations.
- Keep layers separate and APIs documented. Make database changes using migrations, not ad hoc edits.
- Use automated tests and actual test/build results to verify completion. Do not claim an unrun test passed.
- This is not production-ready: deployment requires a separate security/privacy review, HTTPS, backup policy, monitoring and properly designed recovery delivery.

## 3. Architecture

Browser / React UI
    -> JSON REST API / FastAPI
        -> Authentication and account services
            -> SQLAlchemy ORM
                -> SQLite

Use a single backend and a single database. No microservices, Redis, Kubernetes or external payment providers. During development, use a Vite proxy for /api calls to FastAPI on localhost. For a production-like deployment, use HTTPS and same-origin UI/API routing.

## 4. Technology decisions

| Layer | Choice | Justification |
| --- | --- | --- |
| UI | React, JavaScript | Reuse form, navigation, dashboard and game components; easy to extend. |
| Frontend tooling | Vite | Simple scaffold, development server and production build. |
| Backend | Python, FastAPI | Readable language, validation, REST endpoints and automatic OpenAPI/Swagger UI. |
| Server | Uvicorn | Runs the FastAPI ASGI application locally. |
| Database | SQLite | No separate database server; easy local development. PostgreSQL may be considered later. |
| Data access | SQLAlchemy | Separates Python models and database access; parameterized queries. |
| Migrations | Alembic | Tracks schema revisions as new fields and tables are introduced. |
| API schemas | Pydantic | Validates requests and explicitly controls safe response fields. |
| Password hashing | Argon2id (maintained library) | Appropriate slow password hashing rather than reversible encryption. |
| Authentication | Opaque, server-side sessions | Simpler revocation and session-duration tracking than long-lived JWTs. |
| Testing | Swagger UI, Pytest, frontend tests | Interactive API learning plus repeatable regression tests. |
| Collaboration | Git, GitHub (optional remote) | Small reviewable checkpoints and reproducibility. |
| Coding environment | VS Code + Codex | Agent works with the repository and reviewed specifications. |
| SDD | Markdown documents | Transparent, lightweight process; no additional SDD tooling required for the MVP. |

Use compatible supported versions of Node.js and Python. Pin backend dependencies and commit the frontend lockfile. The application does not need an OpenAI API key or use an AI API.

## 5. Database model

All timestamps are UTC; display in the user's local timezone. Use migrations for additions and changes. Foreign keys must be enforced. Enforce uniqueness for username and normalized email.

### users
| Field | Type | Constraint / meaning |
| --- | --- | --- |
| user_id | integer | primary key |
| username | string | required, unique |
| email | string | normalized, required, unique |
| phone_number | nullable string | optional; retain + and leading zeroes |
| password_hash | nullable string | required for active/suspended accounts; null only during pending setup; never included in API responses |
| role | string | player or admin; default player |
| status | string | active, suspended or pending_setup |
| plan_id | integer | foreign key to gaming_plans; default Free |
| created_at | datetime | creation timestamp |
| updated_at | datetime | modification timestamp |

A phone number is personal data, not a required login credential. Do not claim verification of phone or email in this MVP.

### gaming_plans
| Field | Type | Constraint / meaning |
| --- | --- | --- |
| plan_id | integer | primary key |
| plan_name | string | unique (seed Free and Premium) |
| description | string | plan entitlements |
| is_active | boolean | whether selectable |

plan assignment is admin-only; no payments or subscription renewal. For MVP, the game is accessible by both plans; plan eligibility rules are an extension, unless specified in Stage 5. Do not deactivate a plan assigned to users without an explicit reassignment policy.

### login_sessions
| Field | Type | Constraint / meaning |
| --- | --- | --- |
| session_id | string | unique record ID, not the bearer secret |
| user_id | integer | foreign key to users |
| session_token_hash | string | unique hash of cryptographically random session token |
| login_order | integer | unique insertion sequence for tied login times |
| login_at | datetime | successful sign-in |
| last_activity_at | datetime | last authenticated API activity |
| logout_at | nullable datetime | explicit sign-out time |
| expires_at | datetime | next server-enforced expiry |
| ended_at | nullable datetime | logout, revocation or effective expiry |
| end_reason | nullable string | logout, expired, suspended, reset or (Stage 5) game_start |

One user can have multiple simultaneous sessions. A new login does not end sessions on other devices. One plan can have many users. Duration for a completed session is max(0, ended_at - login_at); for an active session use current time capped by expiry. Expired sessions must not appear active even if cleanup has not executed. When the browser is closed, a reliable immediate logout timestamp is unavailable; classify by expiry and do not treat session duration as gameplay time.

Session policy: 15-minute idle timeout with an 8-hour absolute cap, refreshed only on legitimate authenticated activity. Logout revokes the current session; suspension or password reset revokes all sessions for that user.

### game_rounds
Each round has a unique string round_id, a session_id foreign key, nine row-major board characters (X, O or period), nullable difficulty (null for local) and nullable result (X, O or draw). Completed solo rows determine account totals through login_sessions. Completed local rows are deleted; the next start replaces unfinished boards.

### admin_audit_logs
| Field | Type | Constraint / meaning |
| --- | --- | --- |
| audit_id | integer | primary key |
| admin_id | integer | foreign key to users |
| target_user_id | nullable integer | foreign key to affected user |
| action | string | account created, reset initiated, plan changed, account suspended/reactivated |
| created_at | datetime | time of action |

Do not log secrets, reset tokens, hashes, request bodies containing credentials or unnecessary personal information.

### account_setup_tokens
Add this table when implementing admin-assisted registration and recovery.
Fields: id (primary key), user_id (foreign key), purpose (setup/reset), token_hash (unique), created_at, expires_at, used_at. Tokens must be cryptographically random, single-use, short-lived (15 minutes), and stored only as hashes. Revoke older tokens for the same purpose. Never allow an admin to retrieve an existing password.

For the local demo only, return the newly issued one-time setup/reset link once to an authenticated administrator for secure delivery to the synthetic player. It must not be placed in audit logs or persisted in plaintext. Real deployment must replace demo delivery with a secure verified delivery/recovery flow. Admin-created accounts have pending_setup status and cannot authenticate until the player sets a password using the one-time setup token. Resetting a suspended account must not reactivate it. The admin bootstrap CLI creates the first admin interactively using a hidden password prompt; no default admin credentials or public elevation endpoint.

## 6. API contract (initial)

All API routes use /api. Use JSON, consistent errors, appropriate status codes and explicit response schemas. Use 401 for invalid/missing authentication; 403 for insufficient privileges; 409 for duplicate registration where appropriate; 422 for invalid input.

| Method | Route | Access / purpose |
| --- | --- | --- |
| GET | /api/health | public; service health only |
| POST | /api/auth/register | public; create player with default plan |
| POST | /api/auth/login | public; verify credentials and issue session cookie |
| GET | /api/auth/me | authenticated; safe profile, plan and remaining_ms; renew=false checks without extending expiry |
| POST | /api/auth/logout | authenticated; revoke session and clear cookie |
| POST | /api/auth/complete-setup | public token flow; set initial or replacement password |
| GET | /api/games | authenticated; available games |
| GET | /api/games/tic-tac-toe/stats | own solo totals |
| POST | /api/games/tic-tac-toe/rounds | newest login; start or rematch |
| POST | /api/games/tic-tac-toe/rounds/{round_id}/moves | owning session; cell and occupied count (ply) |
| POST | /api/games/tic-tac-toe/private/create | issue a one-use invitation |
| POST | /api/games/tic-tac-toe/private/replace | waiting host only; room_id and number; invalidate the old invitation |
| POST | /api/games/tic-tac-toe/private/join | redeem code; start for both newest sessions |
| POST | /api/games/tic-tac-toe/private/sync | own room, presence and private totals; no login renewal |
| POST | /api/games/tic-tac-toe/private/move | participant; room_id, number, cell and ply |
| POST | /api/games/tic-tac-toe/private/rematch | participant vote by room_id and number |
| POST | /api/games/tic-tac-toe/private/leave | participant closes room by room_id and number |
| GET | /api/admin/users | admin; paginated safe user directory |
| POST | /api/admin/users | admin; create a pending player and one-time setup link |
| PATCH | /api/admin/users/{user_id} | admin; allowlisted plan and status changes for player accounts only |
| POST | /api/admin/users/{user_id}/reset-password | admin; issue one-time reset link for player |
| GET | /api/admin/sessions | admin; paginated safe session activity, derived duration |
| GET | /api/admin/plans | admin; list active/inactive sample plans |
| GET | /api/admin/audit-logs | admin; view admin action history |

Player accounts cannot use admin endpoints. An admin cannot create/promote another admin via the public or admin UI in this MVP. Never return token hashes, password hashes or actual session bearer tokens in user/session listing responses.

Auth approach: set a random opaque session ID in an HttpOnly cookie, SameSite=Lax, Secure when HTTPS is enabled. Retain only a hash of the bearer token in the database. Rotate on login; revoke on logout. Use same-origin requests and enforce CSRF protection (token and/or strict Origin checks for state-changing requests), including login. Restrict development origins explicitly; do not use permissive credentialed CORS. Rate-limit login and recovery attempts. Return a generic incorrect-login error for unknown users and wrong passwords.

## 7. Access and UI

Public: read-only game preview, login, registration, password setup/reset.
Player: dashboard, game, own profile (username, email, phone if present, current plan).
Admin: separate admin dashboard reached after login with the same authentication service; user list/search, create account, update player plan/status, initiate password reset, session history and audit logs.
Admin view must never show secrets. Backend denies unauthorized data access even if someone types an admin URL.

## 8. Development stages and acceptance criteria

### Stage 1 — Frontend prototype (implemented and validated)
- Scaffold React + Vite (JavaScript), routes, reusable form components, and original gaming style.
- Build Login, Registration, player dashboard, profile, admin dashboard with dummy records, and game placeholder. Clearly mark mock interactions as demo-only, not real authentication.
- Simulate success/error states without storing real credentials anywhere (including localStorage). Do not build a fake credential collection system. Mock role selection only for demonstrating UI; it is not security.
- Validate required fields and basic form feedback, responsive layout and routing.
- Acceptance: run local UI, forms render and show expected validation, sample dashboards can be previewed, npm run build succeeds. No real backend or database yet. Stop for review.

### Stage 2 — Backend and database (implemented and validated)
Decisions from the Stage 1 review (2026-12-22):

- Support future sign-in by normalized email or username. The login endpoint and UI integration remain in Stage 3.
- Preserve username capitalization for display but enforce case-insensitive uniqueness and lookup at the database level. Reject `neonfox` if `NeonFox` exists.
- Require 3–24 ASCII letters, digits or underscores for usernames. This excludes `@` so a username cannot be mistaken for an email.
- Keep phone optional and unverified. Missing phone must not block registration; preserve leading zeroes and any leading plus sign.
- Seed only Free and Premium. A fresh migration must leave users empty until explicitly created; preview players remain fixtures, not database seeds.
- Include users, gaming_plans, login_sessions and admin_audit_logs in Stage 2 migrations and foreign-key tests. Session behavior, audit event recording and the account_setup_tokens migration for setup/recovery belong to Stage 3.

Implementation scope:

- Set up Python virtual environment, FastAPI, Uvicorn, SQLAlchemy, Alembic, Pydantic and test setup.
- Create database tables and migration, seed Free/Premium, implement user service and Argon2id password functions. Add first-admin bootstrap CLI.
- Acceptance: fresh migration succeeds, duplicate emails/usernames rejected, foreign keys work, seeded plans exist, password hashing and verification tests pass. No secrets in Git.

### Stage 3 — API and integration
[Requirements](specs/03-api-integration/spec.md) · [Plan](specs/03-api-integration/plan.md) · [Tasks](specs/03-api-integration/tasks.md)

- Registration returns to login without starting a session. Use separate Players, Sessions and Audit log tabs in the admin dashboard. Opening the game placeholder never revokes sessions.
- Implement endpoints from section 6, with request/response schemas, sessions and expiry, CSRF/rate limits, admin provisioning/recovery and audit service. Wire the frontend to real endpoints and remove demo auth mechanisms.
- Acceptance: Swagger/OpenAPI describes endpoints; real registration/login/logout work; refresh retains valid session; admins can manage players without exposing secrets; regular users cannot access admin endpoints.

### Stage 4 — Authentication and testing
[Requirements](specs/04-testing/spec.md) · [Plan](specs/04-testing/plan.md) · [Checklist](specs/04-testing/tasks.md)

- Automatically clear protected content and return to Login (/login) when the server session expires. Do not wait for another click or let background checks extend the session.
- Test Chromium, WebKit and Firefox at 375px and 1280px. Deliver both an interactive expected-versus-actual report and a Markdown checklist with sanitized evidence.
- Run automated unit/integration tests and UI checks.
- Verify invalid credentials, duplicate registration, malformed inputs, unauthenticated requests, player attempting admin access, client-supplied role escalation, expired/revoked sessions, logout, suspension, single-use reset, session duration, audit actions, and secret-free API responses.
- Test client navigation and backend authorization independently.
- Acceptance: automated suite and frontend build succeed, manual test matrix completed, remaining defects documented and blocking issues fixed.

### Stage 5 — Gaming MVP and final build
[Requirements](specs/05-gaming-mvp/spec.md) · [Plan](specs/05-gaming-mvp/plan.md) · [Tasks](specs/05-gaming-mvp/tasks.md)

- Tic-Tac-Toe for both plans: solo against Easy, Normal or Hard, plus two people sharing one device. Show the current plan on the dashboard.
- Persist per-account solo wins, losses and draws in SQLite. Local two-player scores are temporary.
- Only the newest active session may start a round. A successful Start or rematch atomically ends older active sessions for that account with a distinct game_start reason. Opening the page, selecting options or a rejected start must not revoke sessions.
- Game and profile routes must require valid player/admin sessions. All privileged behavior enforced server-side.
- Add README setup/run/test commands, .env.example, dependency pins and final build instructions.
- Acceptance: new developer can reproduce setup from README, database migrations work, fresh player can register/login/play/logout, admin workflows work, backend tests and npm run build pass. Document local demo limitations. No deployment required.

### Stage 6 — Dockerization (local only)

Stage 5 merged into local main at b7a7ec1. See the [outcomes](specs/06-dockerization/spec.md), [design](specs/06-dockerization/plan.md) and [checklist](specs/06-dockerization/tasks.md). Local packaging is separate from GitHub publication and live hosting.

### Stage 7 — GitHub and continuous integration

[Requirements](specs/07-github-ci/spec.md) · [Plan](specs/07-github-ci/plan.md) · [Tasks](specs/07-github-ci/tasks.md)

Prepare read-only CI for native tests, migrations, production build, Docker browser checks, persistence and image scanning. Distinguish a local rehearsal from hosted evidence. Confirm the destination, history and visibility before any publication. Image releases and public hosting remain separate.

### Stage 8 — Private Tic-Tac-Toe

[Requirements](specs/08-private-matches/spec.md) · [Plan](specs/08-private-matches/plan.md) · [Tasks](specs/08-private-matches/tasks.md)

Extend Stage 5 with private matches in separate browser profiles on one computer. Host starts; mutually accepted rematches alternate marks. Session-bound private_rooms store the board, hashed invitation, presence times and rematch vote. Each completed round writes two private_results keyed by room, round number and account. Unfinished rounds never score.

### Stage 9 — Local demo and portfolio
[Requirements](specs/09-demo-readiness/spec.md) · [Plan](specs/09-demo-readiness/plan.md) · [Tasks](specs/09-demo-readiness/tasks.md)

The root is a static preview; all play stays authenticated. Make lost invitations replaceable and show presence warnings. Include private matches in CI. Rivalry features and hosting are separate decisions.

### Stage 10 — Rivalries and trusted devices
[Requirements](specs/10-launch-features/spec.md) · [Plan](specs/10-launch-features/plan.md) · [Tasks](specs/10-launch-features/tasks.md)

Allow explicitly enabled HTTPS on trusted private Wi-Fi for synthetic accounts only. Include backup-code recovery, participant-only records and replays, first-to-two series, private four-person cups, opt-in standings and accessibility checks. Defaults stay local; no public launch. See [API additions](specs/10-launch-features/api.md).

## 9. Proposed repository structure

    gaming-api-project/
      PROJECT_SPEC.md
      AGENTS.md
      README.md
      .gitignore
      .env.example
      specs/
        01-frontend/
          spec.md
          plan.md
          tasks.md
        02-backend/
        03-api-integration/
        04-testing/
        05-gaming-mvp/
        06-dockerization/
        07-github-ci/
        08-private-matches/
        09-demo-readiness/
        10-launch-features/
      frontend/
        src/
        package.json
      backend/
        app/
        alembic/
        tests/
        requirements.txt

Create only the needed implementation files per stage. Each feature folder will have spec.md (scope and acceptance), plan.md (design), tasks.md (ordered checklist). AGENTS.md should summarize the constitution and direct Codex to read PROJECT_SPEC.md and the active stage files before editing.

## 10. Original setup and Stage 1 prompts (historical)

These steps describe the initial bootstrap. For the current checkout, use the [setup guide](docs/guide.md#run-the-backend) instead.

1. Install VS Code, Git, a supported Node.js LTS release and Python 3.12+ (or a supported version required by selected dependencies). Verify from a terminal: git --version, node --version, npm --version, python3 --version.
2. Create a new folder: mkdir gaming-api-project ; cd gaming-api-project ; git init.
3. Copy this PROJECT_SPEC.md into the root. Open that folder in VS Code (File > Open Folder). Optionally use code . if the VS Code shell command is installed.
4. Install the official Codex extension (publisher OpenAI), open its sidebar, and sign in. Use the local repository. Link: https://marketplace.visualstudio.com/items?itemName=OpenAI.chatgpt
5. Ask Codex to execute the bootstrap prompt below. Review file changes before proceeding.
6. Commit the specification and planning files: git add PROJECT_SPEC.md AGENTS.md README.md .gitignore specs ; git commit -m "Define project specification and Stage 1 plan".
7. Ask Codex to implement Stage 1 only using the implementation prompt. Review changes and run tests/build.

### Bootstrap prompt (copy into Codex)

> Read PROJECT_SPEC.md in full. Do not implement application code yet. Create AGENTS.md summarizing the constitution, create a README with the project objective and stage roadmap, and a .gitignore excluding .env, local databases, .venv, node_modules, dist, Python caches and test caches. Create specs/01-frontend/spec.md, plan.md and tasks.md with exact Stage 1 acceptance criteria. Use React + Vite and JavaScript. List assumptions and any open questions. Stop after planning and report all created files.

### Stage 1 implementation prompt

> Read PROJECT_SPEC.md, AGENTS.md and the three files in specs/01-frontend. Implement Stage 1 only, following the approved task list. Scaffold the frontend inside frontend/, build the listed pages with clearly labeled mock data and no real credential storage, and run the frontend checks and npm run build. Show a concise file-change summary, commands to run locally, test results and remaining issues. Do not implement the backend, database, real authentication or Stage 2. Update the task checklist only for verified tasks and stop for review.

### Stage 1 local run (after coding)

    cd frontend
    npm install
    npm run dev

Open the localhost URL printed by Vite (often http://localhost:5173). Verify the frontend manually. In a second terminal:

    cd frontend
    npm run build

If Stage 1 has a test script, execute the test command documented by Codex. Resolve failures before committing. Review git status and git diff, then commit reviewed changes. Repeat the spec/plan/tasks/implement/validate cycle for Stage 2 only after approving Stage 1.

## 11. Decisions pending / assumptions

- React + Vite and Markdown SDD are in use. Python + FastAPI and SQLite are the Stage 2 baseline. Stage 5 provides playable Tic-Tac-Toe.
- Phone collection is optional; actual phone/email verification and billing are excluded.
- The MVP is local only. Real account recovery delivery, production deployment, retention policy, privacy review and paid subscriptions are out of scope.
- Durations are authentication-session estimates, not time spent playing.

## 12. References

- SDD course: https://www.youtube.com/watch?v=hy8UstR2NEg
- Course overview: https://www.deeplearning.ai/courses/spec-driven-development-with-coding-agents
- FastAPI capabilities: https://fastapi.tiangolo.com/features/
- OWASP password storage: https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html
- OWASP sessions: https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html
- OWASP authorization: https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html
- OWASP CSRF: https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html
- Codex IDE: https://learn.chatgpt.com/docs/codex/ide
