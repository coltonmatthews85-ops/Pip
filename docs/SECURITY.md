# Security model

## Current protections
- Dashboard login uses a signed, HTTP-only session cookie when `PIP_ADMIN_PASSWORD` is set.
- Production startup refuses to run without a long dashboard password and a unique session secret.
- Login attempts are throttled in-process.
- CORS is restricted to configured website origins.
- The AI worker has a strict local action allowlist and cannot call arbitrary tools.
- Email records are drafts only. Approval decisions are recorded but never execute external actions.
- Real-money functionality is disabled; the wallet is fictional.

## Important remaining hardening
This is an early single-owner prototype, not a security-audited public service. Before public deployment:
- Put the API behind HTTPS and a reverse proxy with persistent rate limiting.
- Review CSRF protections and session lifecycle; use a mature identity provider if multiple users are introduced.
- Move to managed PostgreSQL with migrations, encrypted backups and tested restores.
- Add structured audit logs, error monitoring and dependency scanning.
- Restrict API docs/OpenAPI in production if not needed.
- Use separate, narrowly scoped credentials for every integration.
- Never put server secrets in Vite `VITE_*` variables, frontend source, GitHub commits or browser storage.

## Never grant Pip
- shell or arbitrary code execution on the host;
- access to unrelated personal accounts or private files;
- permission to change its own safety rules or credential scopes;
- unsupervised sending, public posting, purchases, payouts or paid infrastructure changes.
