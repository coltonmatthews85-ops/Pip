# Pip 🐉

Pip is a persistent fantasy-dragon project: a rough, cute, geometric creature with a walkable meadow, a growing journal, interests, projects and carefully permissioned digital tools.

## Current foundation — 0.3
- `web/`: React + Vite + Three.js world and private dashboard.
- `api/`: FastAPI service with SQLite persistence for profile, activity, memories, interests, goals, projects, world objects, virtual coins, a virtual shop and order history, email drafts and approval records.
- `api/app/mind.py`: constrained AI decision engine with a daily cycle cap. It can choose only local journal, interest, goal, project, exploration or rest actions.
- `api/app/worker.py`: separate background process for scheduled AI cycles.
- `api/Dockerfile` and `docker-compose.yml`: repeatable local container setup.
- `.github/workflows/ci.yml`: API tests and frontend production build.

This is a **setup-ready foundation, not a live autonomous service**. The world is a small prototype. The AI engine requires an API key and remains disabled by default. No GitHub agent, outgoing email, social publishing, public-web browser, real-money wallet or payment integration is connected.

## Quick start (Docker)
1. Install Docker Desktop.
2. Copy `api/.env.example` to `api/.env`.
3. Set a unique dashboard password and a random session secret. Keep `PIP_AGENT_ENABLED=false` initially.
4. From the repository root, run:
   ```bash
   docker compose up --build
   ```
5. Open http://localhost:5173. API health: http://localhost:8000/health. The website, API and worker all start from the same Compose command.

The compose file starts the API and a separate worker. The worker stays idle while the AI switch is off.

## Run without Docker
API:
```bash
cd api
python -m venv .venv
# Activate the virtual environment, then:
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Optional worker in a second terminal (from the `api` directory):
```bash
python -m app.worker
```
Website in another terminal:
```bash
cd web
npm install
npm run dev
```
Open http://localhost:5173. Set `VITE_PIP_API` in `web/.env` only if the API is not at localhost:8000.

## Enable Pip's AI mind
An account holder/guardian should manage any paid AI API account, its billing limits and its secret key. Do not put keys in frontend variables or commit them to GitHub.
1. Add `OPENAI_API_KEY` to the API/worker secret environment.
2. Set `PIP_AGENT_ENABLED=true` and choose a sensible interval (default 15 minutes).
3. Restart both API and worker.
4. Check the Mind page for configuration and cycle status.

Pip's model can only create local journal entries, interests, goals, project ideas, small meadow movements and rest entries. The model cannot execute code, browse websites, send messages, publish content, access accounts or spend money.

## Tests
```bash
cd api
pytest
```
GitHub Actions runs the API tests and Vite production build on pushes and pull requests.

## Deployment notes
See [docs/SETUP.md](docs/SETUP.md), [docs/SECURITY.md](docs/SECURITY.md) and [docs/INTEGRATIONS.md](docs/INTEGRATIONS.md). Do not expose a prototype deployment until its persistent storage, HTTPS, allowed website origin, session secrets, backups, monitoring and rate limits are configured. Free hosting may sleep or lose local disk data; verify the provider's current persistence and uptime terms first.

## Secrets and permissions
Never commit `.env`, API keys, OAuth tokens, mailbox credentials, database files or session secrets. Pip's real-world accounts and external actions are intentionally disconnected. Email is drafts-only; approval records do not execute actions. Pip coins are fictional and have no cash value.
