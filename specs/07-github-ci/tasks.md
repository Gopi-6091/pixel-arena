# Stage 7 checklist

[Requirements](spec.md) · [Design](plan.md)

- [x] T01 Inspect baseline, CI prerequisites and remote status (AC1, AC5).
- [x] T02 Define pinned, read-only Actions workflow and manual verification (AC1–2).
- [x] T03 Exercise disposable Compose services and scan both runtime images (AC3).
- [x] T04 Lint workflow and repeat local checks from a clean export (AC4).
- [x] T05 Review staged changes, document evidence and commit locally (AC4).
- [x] T06 Confirm publication choices and review content and author metadata (AC5).
- [x] T07 Connect the approved remote, publish only the agreed content and verify hosted CI (AC5).

## Evidence

Initial baseline, 24 December 2026: clean local main at 2c8ed53. Docker Engine 28.4.0 available. No Git remote, GitHub CLI signed out. Existing local commits contain a machine-specific author address. No GitHub publication or hosted run yet.

### Local rehearsal · 24 December 2026

- actionlint 1.7.12 validated the workflow. sh -n and Prettier passed for the scanner and browser runner. Commit references checked against the three upstream action tags.
- Clean staged export on Apple Silicon: fresh Python 3.13 environment, pip check, alembic upgrade head, alembic check, npm ci, 33 Pytest and 13 Vitest tests and Vite build passed. The native verifier passed 80/80 report rows; offline report checks passed in all six browser/width combinations. Counts overlap.
- First Compose scan failed because Docker interpreted a bare 64-character image ID as a repository name. Normalized the sha256 prefix and ran the scanner as the invoking user to keep temporary cache files removable. Repeated node frontend/browser/compose.mjs --scan from the export: all five checkpoints passed, including score persistence and restore. No High/Critical findings in either Linux ARM64 image. A separate simulated first-image failure still scanned the second image and returned nonzero.
- Gitleaks found no matching secrets in 16 prior commits or the staged changes. Reviewed tracked filenames and document author fields. This does not resolve the local Git author address or authorize publication.
- The local rehearsal did not include GitHub-hosted Linux AMD64 jobs; see hosted results below.

### Publication preparation

Selected a private pixel-arena repository and a clean snapshot, keeping historical commits local. A second redacted Gitleaks check of all 17 development commits reported no matches. Confirmed the authenticated owner and checked that the repository did not exist before creating it.

### Hosted results

- Created [Gopi-6091/pixel-arena](https://github.com/Gopi-6091/pixel-arena), confirmed private visibility and an empty remote, then published snapshot `abf1d1f` as main. Verified a parentless commit, no-reply author and the same Git tree as the reviewed development branch. No deployment or registry upload.
- The original development checkout uses `github-publication` to track `origin/main`. Its original local history is intentionally separate. Do not force-push the development history. New clones can work directly from the published main branch.
- [First hosted run](https://github.com/Gopi-6091/pixel-arena/actions/runs/51584782589) passed both jobs on GitHub-hosted Ubuntu 24.04. Logs confirmed 33 Pytest tests, 13 Vitest tests, production build, all five Docker checkpoints and both image scans. No High/Critical findings were reported. Full cross-browser verification is manual and was not part of this push.
