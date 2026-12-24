# Pixel Arena — Gaming Authentication API

A local learning project for an original gaming website. Players register, sign in, view their profile and plan, play a game and sign out. Administrators manage player accounts and inspect session activity. Free and Premium are sample plans, not paid subscriptions.

## Stage 7 — GitHub Actions

[CI workflow](.github/workflows/ci.yml) · [Requirements](specs/07-github-ci/spec.md) · [Design](specs/07-github-ci/plan.md) · [Verification and remaining steps](specs/07-github-ci/tasks.md)

[Gopi-6091/pixel-arena](https://github.com/Gopi-6091/pixel-arena) is private. See [Actions runs](https://github.com/Gopi-6091/pixel-arena/actions) for current results. The publication snapshot excludes local Git author metadata. Commit IDs in the stage history refer to the original development repository. CI runs tests and image checks only; it does not publish containers or host the app.

### What CI checks

- Pull requests targeting main and pushes to main: install dependencies, verify migrations, run Pytest and Vitest, and build the UI. A second job checks the Docker app with Chromium and scans the actual running images for High and Critical findings.
- Manual run: choose **Actions → Pixel Arena CI → Run workflow**. This adds Chromium, Firefox and WebKit at both widths plus the offline report checks. It does not publish anything.
- To rehearse locally, follow the native setup and [full verification](#stage-5-verification) below. With Docker running and port 18080 free, run `node frontend/browser/compose.mjs --scan` from the root. The scanner downloads the advisory database once, then examines both image archives offline. A failed database download, scanner error or High/Critical finding fails the check. Review the package and fixed version, update the image, and repeat the check rather than ignoring the failure.

## Stage 6 · Run with Docker

From the repository root with Docker Desktop running (or Docker Engine with Compose v2), run:

    docker compose up --build -d --wait
    docker compose ps
    curl -fsS http://127.0.0.1:8080/api/health

The first build downloads base images and dependencies. The app itself needs no host Node or Python. Expect two healthy services and JSON containing OK. Open [Pixel Arena](http://127.0.0.1:8080/login). Register a **synthetic** player, sign in and play. This is a new database, not a copy of the native preview. There are no preset accounts.

**How it works:** Compose reads [compose.yaml](compose.yaml). The [web build](frontend/Dockerfile) uses Node to compile React, then ships the output with [Nginx](frontend/nginx.conf). Only the web port is published, on loopback. Requests to /api go to api:8000 on the internal network; other application routes load React. The [API image](backend/Dockerfile) runs migrations before FastAPI. The web service waits for API health. Both run as non-root users. SQLite lives in the arena-data named volume mounted at /data, not in the image.

**Try it:** finish a solo game, note the totals and sign out. Run the following when no one else is using this local stack, then sign in again. The containers have new identities; the score stays because the volume is reused.

    docker compose up -d --force-recreate --wait

### Operate the stack

| Goal | Command |
| --- | --- |
| Inspect startup | `docker compose logs --tail=50 api web` |
| Check schema against models | `docker compose exec api alembic check` |
| Create the first synthetic admin using hidden prompts | `docker compose exec api python -m app.bootstrap` |
| Stop but keep containers and data | `docker compose stop` |
| Resume | `docker compose up -d --wait` |
| Remove containers and network, keep data | `docker compose down` |

Do **not** add `-v` to down for your regular project: it deletes the volume. Use the same Compose project name and directory across runs. If you change directories, check `docker compose ls` and `docker volume ls` before assuming data is lost. If the daemon is unreachable, start Docker Desktop. If a migration fails, check the logs and volume permissions rather than resetting the database.

If 8080 is busy, export `ARENA_PORT=8081` before starting Compose and browse to http://127.0.0.1:8081. Use 127.0.0.1, not localhost: the exact origin is required for writes. Compose sets a separate cookie name per port and disables the native Swagger origin exception. Cookies are still shared by hostname, so use separate browser profiles for isolation. The native commands below still work independently.

### Backup and rehearse a restore

Use a private directory outside Git. The backup includes account and session data; do not share it. These examples use a POSIX shell. SQLite's backup operation takes a consistent snapshot while the app is running.

    umask 077
    backup_dir=$(mktemp -d "$HOME/pixel-backup.XXXXXX")
    echo "$backup_dir"
    docker compose exec -T api python -c 'import os,sqlite3,sys; db=sqlite3.connect(os.environ["PIXEL_ARENA_DB"]); copy=sqlite3.connect(":memory:"); db.backup(copy); sys.stdout.buffer.write(copy.serialize())' > "$backup_dir/arena.sqlite3"

Only continue after a successful backup. Restore into a **new** project on a free port, never over an existing database. The exclusive file creation below refuses to overwrite a file. Keep the same terminal for the variables.

    restore_project="arena-restore-$(date +%s)"
    docker compose -p "$restore_project" build
    docker compose -p "$restore_project" run --rm -T --no-deps api python -c 'import os,sys; f=open(os.environ["PIXEL_ARENA_DB"],"xb"); f.write(sys.stdin.buffer.read()); f.close()' < "$backup_dir/arena.sqlite3"
    ARENA_PORT=18081 docker compose -p "$restore_project" up -d --wait
    ARENA_PORT=18081 docker compose -p "$restore_project" exec -T api alembic check

Visit http://127.0.0.1:18081 in a separate browser profile, sign in and compare the score. Stop the rehearsal with `ARENA_PORT=18081 docker compose -p "$restore_project" down`. This retains the restored volume.

### Refresh and check the runtime images

The API uses Alpine Python with pip confined to a build stage. The web image uses slim Nginx. Both apply Alpine package updates during the build. Restarting a container alone does not install fixes. To refresh the base images and bypass cached package layers, run:

    docker compose build --pull --no-cache
    docker compose up -d --wait
    docker compose images

In Docker Desktop, select **Images** and match the IDs from the last command, not earlier builds. Scan both current images. If signed in to Docker Scout, you can also run `docker scout cves local://gamin-api-project-api:latest` and the equivalent for `gamin-api-project-web:latest` (adjust names if the project directory differs). Different scanners may report different severities. See the [recorded Trivy results](specs/06-dockerization/tasks.md#pre-merge-image-scan).

### Verify Docker changes

For maintainers with frontend dependencies and Playwright Chromium installed, leave port 18080 free and run `node frontend/browser/compose.mjs` from the repository root. It creates two randomly named Compose projects, checks the actual browser and API, recreates containers, restores a snapshot, then removes only those disposable stacks and volumes. The native six-configuration matrix is separate. See [Stage 6 evidence](specs/06-dockerization/tasks.md). Linux ARM64 was exercised locally and Linux AMD64 on [GitHub Actions](https://github.com/Gopi-6091/pixel-arena/actions/runs/51584782589). No image has been published and no hosting is configured.

## Stage 5 native demo

1. If servers stopped, follow [backend](#run-the-backend) and [frontend](#run-the-preview) below in separate terminals. Existing installs can reuse dependencies; stop the old API before running `alembic upgrade head`. Keep the existing database. Expected revision: `83f61ca3049e`.
2. Check [health through Vite](http://127.0.0.1:5173/api/health) for OK. [Sign in](http://127.0.0.1:5173/login) with a synthetic player. Both plans can open Tic-Tac-Toe. Solo starts as X; Easy plays randomly, Normal wins or blocks, Hard plays optimally. Finish a round and sign in again to check the combined record.
3. Try Two players on one device. Select squares 1, 4, 2, 5, 3 (numbered left to right). X wins across the top. Rematch retains the score; leaving resets it. Refreshing abandons unfinished play without scoring.
4. Sign into the same account in two browser profiles. Opening setup signs out neither. Start on the older login should fail with 409. Start on the newer login ends the older session; refresh the older profile to see Login. Admin Sessions shows “New game on another device”.
5. After changes run [verification](#stage-5-verification) and review the [report](http://127.0.0.1:5173/report.html). For a standalone production build run `npm run build` in frontend; output is in dist, not a deployed server.

## Review files · 23 December 2026

- [Project guide](docs/Pixel-Arena-Project.docx) — architecture, schema, API examples, setup and limitations.
- [Testing report](docs/Pixel-Arena-Testing.docx) — scenario evidence, the delayed statistics error fix, regression tests and rerun commands.
- [Interview preparation](docs/Pixel-Arena-Interview.docx) — a short pitch, 15 technical questions with sample answers and a demo sequence.

The final clean-install check passed 33 backend tests, 13 frontend tests, the production build and all 80 report rows. The rows include suite summaries and selected API tests, so they are not additional independent tests. No known Stage 5 blocker remains. See the [validation evidence](specs/05-gaming-mvp/tasks.md).

## Stage history

**Stage 1 implemented and validated in `9c67327`.** [Run Pixel Arena](#run-the-preview) or review the [verification record](specs/01-frontend/tasks.md#evidence). The original public preview has been replaced by the integrated UI.

**Stage 2 implemented and validated in `1d686a4`.** See [requirements](specs/02-backend/spec.md), [design](specs/02-backend/plan.md) and [validation](specs/02-backend/tasks.md). The [master specification](PROJECT_SPEC.md) and [working agreement](AGENTS.md) govern later stages.

**Stage 3 implemented and validated:** [requirements](specs/03-api-integration/spec.md), [plan](specs/03-api-integration/plan.md) and [checklist](specs/03-api-integration/tasks.md). Run the backend first, then the frontend. Use only synthetic accounts.

**Stage 4 implemented and validated** — [requirements](specs/04-testing/spec.md), [plan](specs/04-testing/plan.md) and [checklist](specs/04-testing/tasks.md). [Open the interactive check report](frontend/report.html).

## Roadmap

1. **Frontend preview** — [requirements](specs/01-frontend/spec.md), [design and validation](specs/01-frontend/plan.md), [checklist](specs/01-frontend/tasks.md). React, JavaScript and Vite with synthetic data only.
2. **Backend and database** — FastAPI on Uvicorn, Pydantic schemas, SQLAlchemy, SQLite, Alembic migrations, seeded plans, Argon2id and admin bootstrap.
3. **API and integration** — proxy /api through Vite, replace previews with server sessions, connect player and admin flows, document OpenAPI.
4. **Authentication and testing** — run Pytest and UI checks for permissions, expiry, revocation, recovery and safe responses.
5. **Gaming MVP (implemented)** — [Tic-Tac-Toe requirements](specs/05-gaming-mvp/spec.md), [design](specs/05-gaming-mvp/plan.md) and [checklist](specs/05-gaming-mvp/tasks.md).
6. **Dockerization** — [requirements](specs/06-dockerization/spec.md), [design](specs/06-dockerization/plan.md), [checks](specs/06-dockerization/tasks.md).
7. **GitHub CI** — [requirements](specs/07-github-ci/spec.md), [design](specs/07-github-ci/plan.md), [checks](specs/07-github-ci/tasks.md).

Each stage follows specify → plan → tasks → implement → validate → review → commit. Review the result before starting the next stage.

## Local prerequisites

Use Git, supported Node.js LTS with npm, and Python 3.12+ for the backend. VS Code is the suggested editor. No AI key or separate database server is needed.

On Apple Silicon with Homebrew's versioned Node 24 installation, select it for the current shell first:

    export PATH="/opt/homebrew/opt/node@24/bin:$PATH"

Verify with `git --version`, `node --version`, `npm --version` and `python3 --version`.

Use only synthetic users. Session durations estimate sign-in time, not gameplay. This MVP does not verify contact details or provide production recovery, billing or deployment.

## Run the backend

From the repository root, with Python 3.13:

    cd backend
    python3.13 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m pip check
    alembic upgrade head
    alembic check
    python -m pytest -q
    python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log

Open http://127.0.0.1:8000/docs to inspect FastAPI. The 17 operations are documented at /openapi.json. Try GET /api/health. Use the app for passwords, not Swagger’s generated command previews. Stop with Ctrl+C. Tests use disposable databases.

Alembic creates an ignored backend/pixel-arena.sqlite3 with only Free and Premium. To choose another file, export PIXEL_ARENA_DB before migration and use the same environment for all commands. Relative paths resolve from backend/. The root [.env.example](.env.example) is a reference, not loaded automatically. Keep custom database files outside Git.

To create the first synthetic administrator, run from backend/ in the activated environment:

    python -m app.bootstrap

Use a 3–24 character handle (ASCII letters, numbers, underscores) and a synthetic email such as first@example.test. Enter and confirm a unique synthetic password of 15–128 characters at the hidden prompts. No password flags or defaults. The command refuses a second administrator. Sign in through the UI to open Players, Sessions and Audit log.

## Run the preview

From the repository root in a second terminal:

    cd frontend
    npm ci
    npm run dev -- --host 127.0.0.1

Open http://127.0.0.1:5173/login. Register a synthetic player, then sign in by username or email. Use a separate browser profile for an admin. Admin-created players need the one-time setup link. Open it in the player's browser; refreshing after the fragment is cleared requires reopening the original link. Links expire after 15 minutes and replacements invalidate older links.

The Vite proxy forwards /api to loopback port 8000. Mutations require the configured UI Origin (default http://127.0.0.1:5173) or http://127.0.0.1:8000 for Swagger. Use 127.0.0.1 consistently. Login, registration, link issuance and link completion each allow 10 attempts per minute per client address, in memory for one worker. A proxy can share this limit across users. Sessions expire after 15 minutes idle or 8 hours total. Logout ends one session; suspension and completed reset end all for that player.

## Repeat the demos

Open [the offline HTTP replay](frontend/replay.html) in a browser or visit http://127.0.0.1:5173/replay.html while Vite is running. This historical Stage 3 capture predates gameplay and includes the 22 demo requests plus an unsupported PUT (405) for comparison with PATCH (200). It does not send requests or change accounts.

After installing the dependencies above, run from the repository root:

    backend/.venv/bin/python backend/demo.py
    cd frontend
    npm test
    npx playwright install chromium
    npm run browser

The HTTP demo starts a temporary local API on port 18423 and prints sanitized summaries for successful and rejected requests. The browser check builds the UI and starts Vite preview on 15173 with a separate temporary API on 18423. Run them sequentially. Both use disposable databases, not your local accounts. The browser check uses three isolated Chromium contexts at each width. No default credentials are installed.

## Stage 5 verification

After the backend and frontend installations above, from the project root:

    cd frontend
    npx playwright install chromium webkit firefox
    cd ..
    backend/.venv/bin/python backend/verify.py

This runs Pytest, Vitest, a production build and the six browser/width combinations sequentially. Keep ports 18423 and 15173 free. Each engine uses a temporary database and a test-only clock; the normal API keeps its 15-minute idle and 8-hour absolute limits. To inspect one engine separately after building, run e.g. `backend/.venv/bin/python backend/demo.py --browser webkit`.

Open [report.html](frontend/report.html) directly with [verification-results.js](frontend/verification-results.js) beside it, or visit http://127.0.0.1:5173/report.html with Vite running. The verifier replaces the sanitized results snapshot and exits nonzero for failures or missed checks. Filter by group, viewport, outcome or text. Report rows include summary checks and are not a count of unique unit tests.

Protected screens now use the server's remaining time. GET /api/auth/me returns remaining_ms; background timer and resume checks send renew=false. The UI hides private content on page hide, checks before restoring it, and returns to Login on expiry without a click. A check never sends a logout that could end a newer session. If a passive request fails, the UI returns to Login without claiming server-side revocation.

After a passing run, `node frontend/browser/report.mjs` verifies offline report loading, layout, group/width/status filters, search and reset in all six browser/width combinations.
