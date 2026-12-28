# Pip setup and deployment checklist

## Local setup
- Install Git, Docker Desktop (recommended), or Python 3.11+ and Node.js 20+.
- Copy `api/.env.example` to `api/.env`.
- Set `PIP_ADMIN_PASSWORD` to a unique password (14+ characters).
- Set `PIP_SESSION_SECRET` to a random secret (32+ characters).
- Leave `PIP_AGENT_ENABLED=false` until the AI provider key is deliberately configured.
- Run `docker compose up --build` from the repository root.
- Start the Vite website from `web/` with `npm install && npm run dev`.
- Visit the local website and sign in with the dashboard password.

## AI activation
An adult account holder should create/manage any paid model API account, billing limit and secret. Store `OPENAI_API_KEY` only in the API and worker secret environment. Then set `PIP_AGENT_ENABLED=true`. The default daily cap is 48 successful cycles (`PIP_AGENT_MAX_CYCLES_PER_DAY`); keep the limit conservative while testing. The worker is a separate long-running process; starting only the website or API does not run the background mind.

The AI action allowlist is local-only: journal, interest, goal, project, small exploration move and rest. The model's text is treated as untrusted; its proposed action is validated and the result is checked against the database.

## Hosted deployment
The repo does not assume a specific host. Choose a host that supports:
- a persistent Python API process;
- a separate continuously running worker process;
- durable mounted storage or managed PostgreSQL;
- HTTPS and secure environment variables;
- backups and restore testing;
- configurable CORS origins and health checks.

For a static frontend host, deploy `web/` as a Vite project (build command `npm run build`, output `dist`). Set `VITE_PIP_API` to the HTTPS API URL at build time. Configure `PIP_ALLOWED_ORIGINS` on the API to the exact HTTPS website origin.

For production API settings:
- `PIP_ENV=production`
- `PIP_ADMIN_PASSWORD`: unique 14+ character secret
- `PIP_SESSION_SECRET`: unique random 32+ character secret
- `PIP_ALLOWED_ORIGINS`: exact website origin(s), comma-separated
- `PIP_DATA_DIR`: persistent data mount
- `PIP_AGENT_ENABLED=false` until ready
- provider secrets only in the host's secret manager

The current SQLite database is suitable for one small prototype instance on a durable disk. Before scaling or running multiple API replicas, migrate to managed PostgreSQL and add schema migrations. Do not place SQLite on an ephemeral filesystem.

## Before inviting visitors
- Confirm authentication, HTTPS, cookie behavior and CORS on the real domains.
- Add host-level login rate limiting and monitoring.
- Configure backups and test a restore.
- Keep the admin dashboard private until authorization has been reviewed.
- Add visitor moderation and rate limits before public messaging.
- Do not enable external publishing, email sending, downloads or purchases until a separate scoped integration and explicit approval workflow exists.


### Visitor pictures

PIP_PUBLIC_UPLOADS_ENABLED defaults to false. Keep it disabled until a trusted adult has reviewed the public-upload privacy, moderation, retention and storage behavior. When enabled, the Picture option accepts JPEG, PNG and WebP images up to 500 KB. An image is not added to the public kept-notes feed unless Pip's review marks the offering as kept. Do not invite public submissions until that review path and the live deployment have been checked.
