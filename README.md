# Pip 🐉

Pip is a persistent fantasy-dragon project: a rough, cute, geometric creature with his own walkable 3D world, website, memories, projects and carefully permissioned digital tools.

## Current milestone
This is the first foundation scaffold, **not yet a deployed autonomous AI**.
- `web/`: React + Vite + Three.js website, dashboard and 3D meadow prototype.
- `api/`: FastAPI backend with SQLite persistence for profile, interests and activity.
- `docs/`: architecture and roadmap.

## Run locally
API (Python 3.11+):
```bash
cd api
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Website (Node.js 20+):
```bash
cd web
npm install
npm run dev
```
Open http://localhost:5173. API: http://localhost:8000.

No credentials or API keys are included. Never commit secrets. External email, public posts, production deployment, paid services and real-money spending require explicit account-holder approval.
