# Pixel Arena

Play Tic-Tac-Toe solo, share a board or challenge friends in private series and four-player cups. Review replays and head-to-head results.

**Stages 1–8:** [Watch the demo](docs/Pixel-Arena-Walkthrough.mp4) · [Slides](docs/Pixel-Arena-Walkthrough.pptx) · [PDF](docs/Pixel-Arena-Walkthrough.pdf)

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
| [9. Demo readiness](specs/09-demo-readiness/) | Game preview, invitation replacement and reconnect warnings |
| [10. Rivalries](specs/10-launch-features/) | Trusted Wi-Fi, recovery codes, series, replays, knockout cups and rankings |

## Run locally

With Docker running, open a terminal in the project folder:

```sh
docker compose up --build -d --wait
```

[Preview the game](http://127.0.0.1:8080/) and register to play. Use separate browser profiles or [trusted Wi-Fi](docs/guide.md#optional-trusted-wi-fi). Use synthetic data only. Stop with `docker compose down` to keep your scores.

[Launch review](docs/launch-review.md) · [Setup and troubleshooting](docs/guide.md) · [Project specification](PROJECT_SPEC.md) · [Interview Q&A](docs/Pixel-Arena-Interview.docx)
