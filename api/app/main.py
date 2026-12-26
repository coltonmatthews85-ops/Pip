from datetime import datetime, timezone
from pathlib import Path
import json
import random
import sqlite3
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB = Path(__file__).resolve().parent.parent / "pip.db"
app = FastAPI(title="Pip API", version="0.2.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_methods=["GET", "POST"],
    allow_headers=["*"],
)

def now():
    return datetime.now(timezone.utc).isoformat()

def connect():
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    return c

def init_db():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS activity (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, title TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS interests (name TEXT PRIMARY KEY, added_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY AUTOINCREMENT, note TEXT NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS goals (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'idea', created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS world_objects (id TEXT PRIMARY KEY, label TEXT NOT NULL, kind TEXT NOT NULL, x REAL NOT NULL, z REAL NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS wallet_transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, amount INTEGER NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("INSERT OR IGNORE INTO state VALUES ('stage','Hatchling')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('location','Meadow')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('coins','100')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('pip_x','0')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('pip_z','2')")
        defaults = [("cottage","Little cottage","cottage",-4,-4),("oak","Old oak","tree",-8,1),("pond","Quiet pond","pond",6,-2)]
        for obj in defaults:
            c.execute("INSERT OR IGNORE INTO world_objects(id,label,kind,x,z,created_at) VALUES(?,?,?,?,?,?)", (*obj, now()))

init_db()

class ActivityIn(BaseModel):
    kind: str = Field(min_length=1, max_length=40)
    title: str = Field(min_length=1, max_length=120)
    detail: str = Field(default="", max_length=1000)

class InterestIn(BaseModel):
    name: str = Field(min_length=1, max_length=80)

class NoteIn(BaseModel):
    note: str = Field(min_length=1, max_length=1000)
    source: str = Field(default="user", max_length=40)

class GoalIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    detail: str = Field(default="", max_length=1000)

class ProjectIn(BaseModel):
    title: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=1000)

class ObjectIn(BaseModel):
    id: str = Field(min_length=1, max_length=40)
    label: str = Field(min_length=1, max_length=80)
    kind: str = Field(min_length=1, max_length=40)
    x: float = Field(ge=-100, le=100)
    z: float = Field(ge=-100, le=100)

class WorldPositionIn(BaseModel):
    x: float = Field(ge=-24, le=24)
    z: float = Field(ge=-24, le=24)

class TransactionIn(BaseModel):
    amount: int = Field(gt=0, le=10000)
    reason: str = Field(min_length=1, max_length=120)
    direction: str = Field(pattern="^(earn|spend)$")

@app.get("/health")
def health():
    return {"status": "ok", "service": "pip-api", "version": "0.2.0"}

@app.get("/profile")
def profile():
    with connect() as c:
        state = {r["key"]: r["value"] for r in c.execute("SELECT key,value FROM state")}
        interests = [r["name"] for r in c.execute("SELECT name FROM interests ORDER BY added_at")]
        counts = {
            "memories": c.execute("SELECT COUNT(*) FROM memories").fetchone()[0],
            "goals": c.execute("SELECT COUNT(*) FROM goals WHERE status='active'").fetchone()[0],
            "projects": c.execute("SELECT COUNT(*) FROM projects").fetchone()[0],
        }
    return {"name":"Pip","species":"Dragon","stage":state.get("stage","Hatchling"),"location":state.get("location","Meadow"),"coins":int(state.get("coins","100")),"interests":interests,**counts}

@app.get("/activity")
def activity(limit: int = 30):
    with connect() as c:
        rows = c.execute("SELECT * FROM activity ORDER BY id DESC LIMIT ?", (max(1,min(limit,100)),)).fetchall()
    return [dict(r) for r in rows]

@app.post("/activity")
def add_activity(item: ActivityIn):
    stamp = now()
    with connect() as c:
        cur = c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",(item.kind,item.title,item.detail,stamp))
    return {"id":cur.lastrowid,"created_at":stamp,**item.model_dump()}

@app.get("/interests")
def interests():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT name,added_at FROM interests ORDER BY added_at DESC")]

@app.post("/interests")
def add_interest(item: InterestIn):
    name = item.name.strip()
    if not name:
        raise HTTPException(400,"Interest cannot be blank")
    with connect() as c:
        c.execute("INSERT OR IGNORE INTO interests(name,added_at) VALUES(?,?)",(name,now()))
    return {"ok":True,"interest":name}

@app.get("/memories")
def memories(limit: int = 50):
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM memories ORDER BY id DESC LIMIT ?",(max(1,min(limit,100)),))]

@app.post("/memories")
def add_memory(item: NoteIn):
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO memories(note,source,created_at) VALUES(?,?,?)",(item.note.strip(),item.source,stamp))
    return {"id":cur.lastrowid,"created_at":stamp,**item.model_dump()}

@app.get("/goals")
def goals():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM goals ORDER BY id DESC")]

@app.post("/goals")
def add_goal(item: GoalIn):
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO goals(title,detail,created_at) VALUES(?,?,?)",(item.title.strip(),item.detail,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("goal","A goal was added",item.title.strip(),stamp))
    return {"id":cur.lastrowid,"title":item.title.strip(),"detail":item.detail,"status":"active","created_at":stamp}

@app.get("/projects")
def projects():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM projects ORDER BY id DESC")]

@app.post("/projects")
def add_project(item: ProjectIn):
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO projects(title,description,created_at) VALUES(?,?,?)",(item.title.strip(),item.description,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("project","Project added",item.title.strip(),stamp))
    return {"id":cur.lastrowid,"title":item.title.strip(),"description":item.description,"status":"idea","created_at":stamp}

@app.get("/wallet")
def wallet():
    with connect() as c:
        balance=int(c.execute("SELECT value FROM state WHERE key='coins'").fetchone()[0])
        rows=[dict(r) for r in c.execute("SELECT * FROM wallet_transactions ORDER BY id DESC LIMIT 50")]
    return {"balance":balance,"transactions":rows,"currency":"Pip coins","is_real_money":False}

@app.post("/wallet/transactions")
def wallet_transaction(item: TransactionIn):
    delta=item.amount if item.direction=="earn" else -item.amount
    stamp=now()
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        balance=int(c.execute("SELECT value FROM state WHERE key='coins'").fetchone()[0])
        if balance+delta < 0:
            raise HTTPException(409,"Pip does not have enough virtual coins for that transaction")
        balance += delta
        c.execute("UPDATE state SET value=? WHERE key='coins'",(str(balance),))
        cur=c.execute("INSERT INTO wallet_transactions(amount,reason,created_at) VALUES(?,?,?)",(delta,item.reason,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("economy", "Virtual coins "+("earned" if delta>0 else "spent"),f"{abs(delta)} coins · {item.reason}",stamp))
    return {"id":cur.lastrowid,"balance":balance,"amount":delta,"reason":item.reason,"created_at":stamp}

@app.get("/world")
def world():
    with connect() as c:
        objects=[dict(r) for r in c.execute("SELECT id,label,kind,x,z FROM world_objects ORDER BY created_at")]
        position = {"x": float(c.execute("SELECT value FROM state WHERE key='pip_x'").fetchone()[0]), "z": float(c.execute("SELECT value FROM state WHERE key='pip_z'").fetchone()[0])}
    return {"name":"Pip's Meadow","objects":objects,"position":position}

@app.post("/world/position")
def save_world_position(item: WorldPositionIn):
    with connect() as c:
        c.execute("UPDATE state SET value=? WHERE key='pip_x'",(str(item.x),))
        c.execute("UPDATE state SET value=? WHERE key='pip_z'",(str(item.z),))
    return {"ok":True,"position":item.model_dump()}

@app.post("/world/objects")
def add_world_object(item: ObjectIn):
    stamp=now()
    with connect() as c:
        try:
            c.execute("INSERT INTO world_objects(id,label,kind,x,z,created_at) VALUES(?,?,?,?,?,?)",(item.id,item.label,item.kind,item.x,item.z,stamp))
        except sqlite3.IntegrityError:
            raise HTTPException(409,"An object with that ID already exists")
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("world","Something new appeared",item.label,stamp))
    return {"ok":True,**item.model_dump()}

@app.get("/mind/status")
def mind_status():
    with connect() as c:
        last=c.execute("SELECT created_at FROM activity WHERE kind='routine' ORDER BY id DESC LIMIT 1").fetchone()
        count=c.execute("SELECT COUNT(*) FROM activity WHERE kind='routine'").fetchone()[0]
    return {"mode":"starter-routines","llm_connected":False,"worker_enabled_by_running_worker":True,"routine_count":count,"last_routine_at":last["created_at"] if last else None,"note":"These are simple scheduled starter routines, not an LLM-driven mind."}

@app.post("/mind/tick")
def mind_tick():
    with connect() as c:
        names=[r["name"] for r in c.execute("SELECT name FROM interests ORDER BY added_at")]
        places=[r["label"] for r in c.execute("SELECT label FROM world_objects")]
        options=[
            ("Took a quiet stroll","Pip wandered around the meadow and spent a little time exploring."),
            ("Paused by the pond","Pip visited the pond and watched the water for a while."),
            ("Looked around the meadow","Pip noticed the places that make up his little home."),
        ]
        if names:
            topic=random.choice(names)
            options.append(("Spent time thinking about "+topic,f"Pip's current interest list includes {topic}. This routine records the topic; it does not claim he researched it."))
        if places:
            options.append(("Visited "+random.choice(places),"Pip's routine selected a saved place in his world."))
        title,detail=random.choice(options)
        stamp=now()
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("routine",title,detail,stamp))
        c.execute("INSERT INTO memories(note,source,created_at) VALUES(?,?,?)",(title+": "+detail,"routine",stamp))
    return {"ok":True,"title":title,"detail":detail,"created_at":stamp}
