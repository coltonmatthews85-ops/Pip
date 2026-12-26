# Pip architecture

- Website: React + Three.js; Pip's public-facing world and operator dashboard.
- Backend: FastAPI; owns validated actions and persistent records.
- Database: SQLite for local development; migrate to PostgreSQL for hosted deployment.
- Mind: a separate AI decision loop with structured tools, persistent memory, permission checks and verified outcomes.
- Integrations: GitHub, email, browser and social publishing use separate scoped credentials.

## Decision cycle
Observe state -> retrieve relevant memories -> choose a structured action -> validate permissions and limits -> execute -> verify the result -> record it. Generated narration is not proof that an action happened.

## Permissions
Autonomous: private notes, local exploration, sandbox projects, interests and virtual currency.
Approval required: protected code changes, external email, public posts, production deployment, real purchases and paid infrastructure. Never access unrelated private accounts, bypass security, alter permission boundaries or expose secrets.

Keep backups independent of the runtime host. Free hosting is for prototyping, not guaranteed uninterrupted uptime.
