# Stage 7 checklist

[Requirements](spec.md) · [Design](plan.md)

- [x] T01 Inspect baseline, CI prerequisites and remote status (AC1, AC5).
- [x] T02 Define pinned, read-only Actions workflow and manual verification (AC1–2).
- [x] T03 Exercise disposable Compose services and scan both runtime images (AC3).
- [x] T04 Lint workflow and repeat local checks from a clean export (AC4).
- [x] T05 Review staged changes, document evidence and commit locally (AC4).
- [ ] T06 Confirm publication choices and review content and author metadata (AC5).
- [ ] T07 Connect the approved remote, publish only the agreed content and verify hosted CI (AC5).

## Evidence

24 December 2026: clean local main at 2c8ed53. Docker Engine 28.4.0 available. No Git remote, GitHub CLI signed out. Existing local commits contain a machine-specific author address. No GitHub publication or hosted run yet.

### Local rehearsal · 24 December 2026

- actionlint 1.7.12 validated the workflow. sh -n and Prettier passed for the scanner and browser runner. Commit references checked against the three upstream action tags.
- Clean staged export on Apple Silicon: fresh Python 3.13 environment, pip check, alembic upgrade head, alembic check, npm ci, 33 Pytest and 13 Vitest tests and Vite build passed. The native verifier passed 80/80 report rows; offline report checks passed in all six browser/width combinations. Counts overlap.
- First Compose scan failed because Docker interpreted a bare 64-character image ID as a repository name. Normalized the sha256 prefix and ran the scanner as the invoking user to keep temporary cache files removable. Repeated node frontend/browser/compose.mjs --scan from the export: all five checkpoints passed, including score persistence and restore. No High/Critical findings in either Linux ARM64 image. A separate simulated first-image failure still scanned the second image and returned nonzero.
- Gitleaks found no matching secrets in 16 prior commits or the staged changes. Reviewed tracked filenames and document author fields. This does not resolve the local Git author address or authorize publication.
- Not run: GitHub-hosted Linux AMD64 jobs. Confirm destination, history and visibility and authenticate before T06–07. No repository, remote workflow run or release created.

### Publication preparation

Selected a private pixel-arena repository and a clean snapshot, keeping historical commits local. A second redacted Gitleaks check of all 17 development commits reported no matches. Confirm the authenticated owner and check for an existing destination before creating a repository. A local rehearsal is not a hosted CI result.
