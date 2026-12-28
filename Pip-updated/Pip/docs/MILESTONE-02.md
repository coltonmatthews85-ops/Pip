# Pip 0.2 — persistent life foundation

## Added in this milestone
- Persistent SQLite records for memories, goals, projects, world objects and wallet transactions.
- API routes to create and read each record.
- Virtual wallet with atomic balance updates and insufficient-balance protection.
- Transparent starter routine endpoint and optional 15-minute worker.
- Dashboard forms for adding interests, goals and project ideas, plus journal, wallet and mind status views.

## Run
API:
```bash
cd api
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Optional routine worker in a second terminal:
```bash
cd api
python -m app.worker
```
Website:
```bash
cd web
npm install
npm run dev
```

## Important limits
The routine engine is deliberately simple and transparent. It records predefined starter activities; it is **not** an AI mind, autonomous internet researcher, or evidence of consciousness. The world renderer is still a static prototype, not yet walkable. Pip coins are fictional ledger entries only. No real-money accounts, purchases, payouts, external email, social posting, or GitHub publishing are connected.

SQLite is suitable for local development. Before public deployment, move to a managed persistent database, add authentication and per-user authorization, rate limits, backups, migrations and secure secret storage. Do not expose the unauthenticated write API to the public internet.
