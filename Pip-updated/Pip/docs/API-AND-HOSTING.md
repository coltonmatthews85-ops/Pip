# API, AI Model and Server Setup

This guide is written for the owner who will provide the AI API key and arrange hosting for the website and Pip's actual backend/worker.

## What you will host

Pip is three running services plus persistent storage:

1. **Website:** React/Vite frontend and 3D renderer. This is the page you visit.
2. **API:** FastAPI backend. Stores world state, profile, memories, interests, projects, wallet, approvals and settings.
3. **Worker:** A persistent background process. This is what lets Pip continue making decisions when nobody has the website open.
4. **Database/storage:** Must persist across restarts and deployments. Back it up.

The website being online does not prove Pip is running. Check the API health endpoint and the worker status independently.

## AI model/API key

Pip needs a reasoning model. The API key is supplied by the owner and belongs on the backend/worker host only.

1. Choose an AI model provider and create an API key under an account managed by an adult account holder.
2. Set a spending limit or usage alert with the provider before enabling the agent.
3. Copy api/.env.example to api/.env on the server.
4. Add the provider/model settings supported by the current code. Never paste the key into the website's web/.env, browser JavaScript, GitHub commits, screenshots or chat messages.
5. Keep PIP_AGENT_ENABLED=false until the API and database have been tested.
6. Start the API, verify /health, then start the worker.
7. Enable the agent with conservative cycle limits and watch the logs and provider usage.
8. If costs, errors or behavior are unexpected, disable the worker or set PIP_AGENT_ENABLED=false.

The codebase should keep provider configuration centralized and should not require code edits merely to change a supported model. The exact environment variable names are defined in api/.env.example; check that file before deployment. If a provider needs a custom base URL, configure it server-side only.

**Never commit a real API key.** If a key is accidentally committed, revoke it at the provider and create a replacement; deleting the text from the latest file does not make the old key safe.

## Website hosting

Build the frontend from the web/ directory:

~~~bash
cd web
npm install
npm run build
~~~

The output is web/dist. Configure the static host to publish that directory. Set the frontend's API base URL to the public HTTPS URL of the Pip API using the supported web/.env.example variable. The host must support SPA fallback routing.

## API and worker hosting

The API and worker need a host that supports persistent processes. A static website host cannot run the worker. The API and worker must use the same persistent database and storage configuration.

For Docker-based hosting:

~~~bash
cp api/.env.example api/.env
# Edit api/.env on the server and set secrets/provider configuration.
docker compose up --build -d
docker compose ps
docker compose logs -f api
docker compose logs -f worker
~~~

Do not assume a free host supports an always-on worker, persistent disk, adequate memory or long-running processes. Verify the current plan and terms before choosing it. If the worker sleeps, restarts frequently or loses its disk, Pip will not have the continuous life requested.

## Required production checks

- HTTPS on the website and API.
- Strong dashboard password and unique session secret.
- Correct allowed-origin/CORS settings.
- Persistent database and storage.
- Automated backups and a tested restore.
- API health endpoint responds.
- Worker reports running and last-cycle timestamp.
- Frontend points to the correct API URL.
- API key is present only on the server.
- Agent starts disabled until explicitly enabled.
- Cycle/token/day limits are set.
- Logs do not expose secrets or private content.
- Global pause/stop control is available.

## Current implementation versus future work

The repository currently contains a FastAPI API, SQLite persistence, a separate worker, a React/Vite site, a basic Three.js world, authentication foundations, a virtual shop and an allowlisted starter mind loop. These are foundations, not the complete vision.

The current starter mind loop is intentionally limited. It does not yet provide the full autonomous expandable sandbox, full character model, true simultaneous shared-world experience, self-invented toolchain, stroke-based drawing education, autonomous code/website creation, public web research or live external integrations. The detailed requirements are in docs/PIP-VISION.md.

## Local development

API:

~~~bash
cd api
python -m venv .venv
# Activate the environment for your operating system.
pip install -r requirements.txt
uvicorn app.main:app --reload
~~~

Worker, in a second terminal from api:

~~~bash
cd api
python -m app.worker
~~~

Website, in a third terminal:

~~~bash
cd web
npm install
npm run dev
~~~

Use local test credentials and a local database during development. Do not use production secrets on a shared or public test machine.
