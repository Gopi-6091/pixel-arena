# Stage 6 — Local design

[Requirements](spec.md) · [Checklist](tasks.md)

## Implementation baseline

Browser → 127.0.0.1:8080 → web (built React assets and reverse proxy) → api:8000 (FastAPI, one worker) → /data (named SQLite volume).

1. **Package the UI.** Build with the committed lockfile and npm ci in a Node builder. Serve only the compiled app from a lightweight static server. Route /api before the SPA fallback; preserve method, path, original Origin and cookies. Keep the offline report and historical replay separate from the app.
2. **Package the API.** Use a compatible slim Python runtime, pinned dependencies and non-root execution. Include Alembic and the bootstrap CLI. Bind Uvicorn inside the Compose network only. Configure PIXEL_ARENA_ORIGIN to the exact browser origin, not the service name. Set PIXEL_ARENA_DB to an absolute writable path under /data.
3. **Protect data.** Mount the directory, not just the SQLite file. Verify ownership on a new volume. Run alembic upgrade head before starting the single API worker; exit on failure. Check the schema separately because /api/health only checks service health. Wait for API health before web startup. Never reset data as a startup workaround.
4. **Prove reproducibility.** Test on a fresh checkout and isolated Compose project. Compare persisted scores after recreation. Test migration from a populated synthetic Stage 5 backup and restore into another volume. Record exact outcomes. Keep the native Vite development proxy as a fallback.
5. **Prepare for GitHub separately.** Review tracked files and history for secrets and private metadata before selecting visibility. Confirm owner, repository and remote history. Proposed CI: tests, build and isolated Compose smoke test per change; full browser matrix before release. Use minimal workflow permissions. If requested, publish versioned images to GHCR only after checks and explicit publication approval.

## Hosting boundary

GitHub can store source, run checks and host container images. GitHub Pages serves static content, not this Python API or its writable SQLite database. A live deployment needs a runtime with persistent storage, HTTPS, reviewed origins and cookies, backups, monitoring and verified recovery delivery. Decide that separately.

References: [Compose startup order](https://docs.docker.com/compose/how-tos/startup-order/) · [GitHub Pages](https://docs.github.com/en/pages/getting-started-with-github-pages/what-is-github-pages) · [GitHub Container Registry](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry)

## Coexistence with native development

Browsers share cookies across ports on one hostname. Use a distinct Docker cookie name per published port to avoid replacing the native sign-in. In Compose accept only the configured web origin for mutations, not the native Swagger exception. Keep the native defaults unchanged. Use separate browser profiles for stronger separation; different ports are not a security boundary for cookies.

## Pre-merge image remediation

Compare both final Linux ARM64 images against the same Trivy advisory database. Docker Scout CLI requires sign-in, so report its result separately if available. Use updated Alpine packages, isolate pip in a builder and preserve non-root runtime, SQLite, Argon2id, migrations and hidden admin setup. Recheck application behavior and persistence before merging. Do not suppress findings.
