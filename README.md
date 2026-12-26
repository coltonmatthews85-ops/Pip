# Pip 🐉

Pip is a persistent fantasy-dragon project: a rough, cute, geometric creature with his own walkable 3D world, memories, projects and carefully permissioned digital tools.

## Current milestone — 0.2
- `web/`: React + Vite + Three.js website, dashboard and 3D meadow prototype with keyboard and touch movement.
- `api/`: FastAPI backend with SQLite persistence for profile, interests, memories, goals, projects, world objects, activity and a fictional coin ledger.
- `api/app/worker.py`: optional scheduled starter-routine worker.
- `docs/`: architecture, roadmap and milestone notes.

This is still a foundation project, **not a deployed autonomous AI creature**. The 3D meadow now supports basic keyboard/touch movement; the routine engine uses predefined starter activities, not an LLM. No email, social media, real-money or GitHub-agent integrations are connected.

## Run locally
API (Python 3.11+):
```bash
cd api
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Optional routine worker (second terminal):
```bash
cd api
python -m app.worker
```
Website (Node.js 20+):
```bash
cd web
npm install
npm run dev
```
Open http://localhost:5173. API: http://localhost:8000.

## Tests
```bash
cd api
pytest
```

## Safety and deployment
No credentials or API keys are included. Never commit secrets. The current API has no user authentication and is for local development only; do not expose write endpoints publicly. Before deployment, add authentication/authorization, rate limits, secure secrets, persistent hosted database, backups and migrations. External email, public posts, production deployment, paid services and real-money spending require explicit account-holder approval. Pip coins are fictional and have no cash value.
