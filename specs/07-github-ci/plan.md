# Stage 7 design

[Requirements](spec.md) · [Checklist](tasks.md)

1. Inspect the Stage 6 merge, Git status, remotes, login state, dependency pins and existing test runners. Keep main unchanged during preparation.
2. Use GitHub-hosted Linux runners. Pin checkout and toolchain actions by commit; disable persisted Git credentials. Run untrusted changes with pull_request, never pull_request_target. Set time limits and cancel superseded branch runs.
3. Use Python 3.13 and Node 24 for native checks. Migrate an empty SQLite database, check schema drift and run Pytest, Vitest and Vite. For manual runs invoke the existing full verifier and offline report tests instead of duplicating results.
4. Build and exercise isolated Compose services. Scan both running image IDs via local archives with a digest-pinned Trivy container, no Docker socket mount and a fresh advisory database. Keep the scanner outside the app images. Fail on scanner errors; do not hide unfixed advisories.
5. Review the workflow with actionlint and rehearse the scripts in a clean staging-index export. Use synthetic accounts only. Keep reports and local database changes out of the working tree.
6. Publication is a separate checkpoint. Confirm destination and permissions, inspect remote history, review author metadata and document properties, and select full history or a separate sanitized snapshot. Never force-push. Verify Actions results and record the link once available.
