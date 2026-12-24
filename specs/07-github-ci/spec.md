# Stage 7 — GitHub and continuous integration

[Design](plan.md) · [Tasks and evidence](tasks.md) · [Master](../../PROJECT_SPEC.md)

Start from local main at 2c8ed53. Prepare repeatable checks before publishing Pixel Arena. CI means automatically verifying a proposed change; it does not deploy the app.

## Acceptance criteria

- AC1: A pull request into main, a push to main or a manual run can trigger checks. Use read-only repository permissions, pinned actions, no stored credentials and no deployment steps.
- AC2: On a clean checkout install pinned backend dependencies and the frontend lockfile. Verify migrations, backend and frontend tests and the production build. Offer the full six-browser/width verification on demand.
- AC3: Verify the Docker stack with Chromium on an isolated Compose project. Check scores after replacement and restore. Scan both runtime images; surface findings and scanner errors as failures according to the selected policy.
- AC4: Validate workflow syntax and commands locally. Document commands, failures and unrun checks. Distinguish local ARM64 evidence from a hosted Linux AMD64 run.
- AC5: Before first publication, confirm owner, name, visibility and history choice; review the selected contents for secrets, personal metadata and local files. Verify the remote and first hosted run before reporting GitHub integration complete.

## Publication decisions

Use a new private repository named pixel-arena under the account authorized via GitHub CLI. Check for a name collision before creation. Preserve development history locally; publish only the reviewed snapshot with a GitHub no-reply identity. Never force-push or change an existing repository without confirming its identity.

Run tests, build, Compose smoke checks and a High/Critical scan gate per change. Run the full matrix on manual dispatch. No registry upload, public hosting or deployment.
