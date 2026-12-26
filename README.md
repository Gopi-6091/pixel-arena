# Pixel Arena

Play Tic-Tac-Toe against the computer, share a board, or invite a friend in another browser profile. Players can save solo and private scores, and admins can manage accounts and review sessions.

## Project stages

Each stage links to its requirements, plan and test results.

| Stage | What we built |
| --- | --- |
| [1. Frontend](specs/01-frontend/) | React and Vite previews for players and admins |
| [2. Backend](specs/02-backend/) | FastAPI account services and a SQLite database |
| [3. API integration](specs/03-api-integration/) | Registration, sign-in and admin controls connected to the API |
| [4. Testing](specs/04-testing/) | Session expiry, access checks and cross-browser tests |
| [5. Gameplay](specs/05-gaming-mvp/) | Three difficulty levels, two-player mode and saved scores |
| [6. Docker](specs/06-dockerization/) | One-command startup and persistent storage |
| [7. GitHub Actions](specs/07-github-ci/) | Automated tests, builds and container security scans |
| [8. Private matches](specs/08-private-matches/) | Invite links, reconnects and alternating rematches |

## Run locally

With Docker running, open a terminal in the project folder:

```sh
docker compose up --build -d --wait
```

Open [Pixel Arena](http://127.0.0.1:8080/login) and register a test account. Use synthetic data only. Stop with `docker compose down` to keep your scores.

[Setup and troubleshooting](docs/guide.md) · [Project specification](PROJECT_SPEC.md) · [Interview Q&A](docs/Pixel-Arena-Interview.docx)
