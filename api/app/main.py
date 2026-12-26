from datetime import datetime, timezone
from pathlib import Path
import sqlite3
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB = Path(__file__).resolve().parent.parent / "pip.db"
app = FastAPI(title="Pip API", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"], allow_methods=["GET", "POST"], allow_headers=["*"])

def connect():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

with connect() as c:
    c.execute("CREATE TABLE IF NOT EXISTS activity (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, title TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS interests (name TEXT PRIMARY KEY, added_at TEXT NOT NULL)")
    c.execute("CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
    c.execute("INSERT OR IGNORE INTO state VALUES ('stage','Hatchling')")
    c.execute("INSERT OR IGNORE INTO state VALUES ('location','Meadow')")
    c.execute("INSERT OR IGNORE INTO state VALUES ('coins','100')")

class ActivityIn(BaseModel):
    kind: str = Field(max_length=40)
    title: str = Field(max_length=120)
    detail: str = Field(max_length=1000)

class InterestIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)

@app.get("/health")
def health():
    return {"status": "ok", "service": "pip-api"}

@app.get("/profile")
def profile():
    with connect() as c:
        state = {r["key"]: r["value"] for r in c.execute("SELECT key,value FROM state")}
        interests = [r["name"] for r in c.execute("SELECT name FROM interests ORDER BY added_at")]
    return {"name": "Pip", "species": "Dragon", "stage": state.get("stage", "Hatchling"), "location": state.get("location", "Meadow"), "coins": int(state.get("coins", "100")), "interests": interests}

@app.get("/activity")
def activity(limit: int = 30):
    with connect() as c:
        rows = c.execute("SELECT * FROM activity ORDER BY id DESC LIMIT ?", (max(1, min(limit, 100)),)).fetchall()
    return [dict(r) for r in rows]

@app.post("/activity")
def add_activity(item: ActivityIn):
    now = datetime.now(timezone.utc).isoformat()
    with connect() as c:
        cur = c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)", (item.kind, item.title, item.detail, now))
    return {"id": cur.lastrowid, "created_at": now, **item.model_dump()}

@app.post("/interests")
def add_interest(item: InterestIn):
    name = item.name.strip()
    with connect() as c:
        c.execute("INSERT OR IGNORE INTO interests(name,added_at) VALUES(?,?)", (name, datetime.now(timezone.utc).isoformat()))
    return {"ok": True, "interest": name}

@app.get("/world")
def world():
    return {"name": "Pip's Meadow", "objects": [{"id":"cottage","type":"cottage","x":-4,"z":-4},{"id":"oak","type":"tree","x":-8,"z":1},{"id":"pond","type":"pond","x":6,"z":-2}]}
