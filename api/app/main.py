from datetime import datetime, timezone
from pathlib import Path
import hmac
import json
import os
import sqlite3
import time
from contextlib import contextmanager
from collections import defaultdict, deque

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATA_DIR = Path(os.getenv("PIP_DATA_DIR", str(Path(__file__).resolve().parent.parent / "data")))
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB = DATA_DIR / "pip.db"
ENV = os.getenv("PIP_ENV", "development").lower()
ADMIN_PASSWORD = os.getenv("PIP_ADMIN_PASSWORD", "")
SESSION_SECRET = os.getenv("PIP_SESSION_SECRET", "local-development-only-change-me")
COOKIE_NAME = "pip_session"
SESSION_MAX_AGE = 12 * 60 * 60
ALLOWED_ORIGINS = [x.strip() for x in os.getenv("PIP_ALLOWED_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",") if x.strip()]
serializer = URLSafeTimedSerializer(SESSION_SECRET, salt="pip-dashboard-session")
login_attempts = defaultdict(deque)

if ENV == "production" and (not ADMIN_PASSWORD or len(ADMIN_PASSWORD) < 14 or "replace" in ADMIN_PASSWORD.lower() or "change" in ADMIN_PASSWORD.lower() or SESSION_SECRET == "local-development-only-change-me" or len(SESSION_SECRET) < 32 or "replace" in SESSION_SECRET.lower() or "change" in SESSION_SECRET.lower()):
    raise RuntimeError("Production requires PIP_ADMIN_PASSWORD (14+ characters) and a unique PIP_SESSION_SECRET (32+ characters).")

if os.getenv("PIP_PUBLIC_VIEW") == "true" and not ADMIN_PASSWORD:
    raise RuntimeError("Set PIP_ADMIN_PASSWORD before letting the public watch.")

app = FastAPI(title="Pip API", version="0.3.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type"],
    allow_credentials=True,
)

def now():
    return datetime.now(timezone.utc).isoformat()

@contextmanager
def connect():
    c = sqlite3.connect(DB, timeout=15)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys=ON")
    try:
        yield c
        c.commit()
    except Exception:
        c.rollback()
        raise
    finally:
        c.close()

def init_db():
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS activity (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT NOT NULL, title TEXT NOT NULL, detail TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS interests (name TEXT PRIMARY KEY, added_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS state (key TEXT PRIMARY KEY, value TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY AUTOINCREMENT, note TEXT NOT NULL, source TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS goals (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, detail TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'active', created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS projects (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT NOT NULL, description TEXT NOT NULL DEFAULT '', status TEXT NOT NULL DEFAULT 'idea', created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS world_objects (id TEXT PRIMARY KEY, label TEXT NOT NULL, kind TEXT NOT NULL, x REAL NOT NULL, z REAL NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS inventory_items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 1, source TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS wallet_transactions (id INTEGER PRIMARY KEY AUTOINCREMENT, amount INTEGER NOT NULL, reason TEXT NOT NULL, created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS email_drafts (id INTEGER PRIMARY KEY AUTOINCREMENT, recipient TEXT NOT NULL, subject TEXT NOT NULL, body TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'draft', created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS approvals (id INTEGER PRIMARY KEY AUTOINCREMENT, action_type TEXT NOT NULL, description TEXT NOT NULL, payload TEXT NOT NULL DEFAULT '{}', status TEXT NOT NULL DEFAULT 'pending', created_at TEXT NOT NULL, decided_at TEXT)")
        c.execute("CREATE TABLE IF NOT EXISTS shop_items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL UNIQUE, description TEXT NOT NULL, price INTEGER NOT NULL CHECK(price > 0), created_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS shop_orders (id INTEGER PRIMARY KEY AUTOINCREMENT, item_id INTEGER NOT NULL, item_name TEXT NOT NULL, quantity INTEGER NOT NULL, total INTEGER NOT NULL, created_at TEXT NOT NULL, FOREIGN KEY(item_id) REFERENCES shop_items(id))")
        c.execute("INSERT OR IGNORE INTO state VALUES ('stage','Hatchling')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('location','Meadow')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('coins','100')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('pip_x','0')")
        c.execute("INSERT OR IGNORE INTO state VALUES ('pip_z','2')")
        defaults = [("food","Berry bush","food",-6,4),("bed","Leaf bed","bed",5,5),("telescope","Old telescope","telescope",-7,-6),("radio","Little radio","radio",7,-4)]
        for obj in defaults:
            c.execute("INSERT OR IGNORE INTO world_objects(id,label,kind,x,z,created_at) VALUES(?,?,?,?,?,?)", (*obj, now()))
        starter_items = [("Leaf badge","A tiny badge Pip found in the meadow.",10),("Cottage lantern","A warm little light for Pip's cottage.",20),("Travel satchel","A small bag for meadow explorations.",15)]
        for name,description,price in starter_items:
            c.execute("INSERT OR IGNORE INTO shop_items(name,description,price,created_at) VALUES(?,?,?,?)",(name,description,price,now()))

init_db()

def authenticated(request: Request) -> bool:
    if ENV != "production" and not ADMIN_PASSWORD:
        return True
    token = request.cookies.get(COOKIE_NAME)
    if not token:
        return False
    try:
        serializer.loads(token, max_age=SESSION_MAX_AGE)
        return True
    except (BadSignature, SignatureExpired):
        return False

@app.middleware("http")
async def require_dashboard_session(request: Request, call_next):
    public_paths = {"/health", "/auth/status", "/auth/login"}
    public_api_paths = {"/api/v1/now", "/api/v1/feed", "/api/v1/mind", "/api/v1/memories", "/api/v1/who", "/api/v1/notes"}
    if request.method == "OPTIONS" or request.url.path in public_paths or request.url.path.startswith("/docs") or request.url.path in {"/openapi.json", "/redoc"}:
        return await call_next(request)
    watching = os.getenv("PIP_PUBLIC_VIEW") == "true" and request.method == "GET" and (request.url.path == "/world" or request.url.path in public_api_paths)
    visiting = os.getenv("PIP_PUBLIC_VIEW") == "true" and request.method == "POST" and request.url.path in {"/visit/message", "/visit/gift"}
    if not visiting and not watching and not authenticated(request):
        return Response('{"detail":"Sign in to Pip first."}', status_code=401, media_type="application/json")
    return await call_next(request)

class LoginIn(BaseModel):
    password: str = Field(min_length=1, max_length=256)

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

class EmailDraftIn(BaseModel):
    recipient: str = Field(min_length=3, max_length=254)
    subject: str = Field(min_length=1, max_length=180)
    body: str = Field(min_length=1, max_length=5000)

class ShopOrderIn(BaseModel):
    item_id: int = Field(gt=0)
    quantity: int = Field(default=1, ge=1, le=10)

class ApprovalIn(BaseModel):
    action_type: str = Field(min_length=1, max_length=60)
    description: str = Field(min_length=1, max_length=500)
    payload: dict = Field(default_factory=dict)

@app.get("/health")
def health():
    return {"status":"ok","service":"pip-api","version":"0.3.0"}

@app.get("/auth/status")
def auth_status():
    return {"required":(bool(ADMIN_PASSWORD) or ENV=="production") and os.getenv("PIP_PUBLIC_VIEW") != "true","public_view":os.getenv("PIP_PUBLIC_VIEW") == "true","session_cookie":COOKIE_NAME}

@app.post("/auth/login")
def login(item: LoginIn, request: Request, response: Response):
    if not ADMIN_PASSWORD:
        if ENV == "production":
            raise HTTPException(503,"Dashboard password is not configured.")
        return {"ok":True,"auth_required":False}
    client = request.client.host if request.client else "unknown"
    attempts = login_attempts[client]
    current = time.time()
    while attempts and current - attempts[0] > 900:
        attempts.popleft()
    if len(attempts) >= 8:
        raise HTTPException(429,"Too many sign-in attempts. Try again later.")
    if not hmac.compare_digest(item.password, ADMIN_PASSWORD):
        attempts.append(current)
        raise HTTPException(401,"That password did not match.")
    attempts.clear()
    token = serializer.dumps({"role":"owner"})
    cross_site = ENV == "production"
    response.set_cookie(COOKIE_NAME,token,max_age=SESSION_MAX_AGE,httponly=True,secure=cross_site,samesite="none" if cross_site else "lax",path="/")
    return {"ok":True,"auth_required":True}

@app.post("/auth/logout")
def logout(response: Response):
    response.delete_cookie(COOKIE_NAME,path="/")
    return {"ok":True}

@app.get("/profile")
def profile():
    with connect() as c:
        state={r["key"]:r["value"] for r in c.execute("SELECT key,value FROM state")}
        interests=[r["name"] for r in c.execute("SELECT name FROM interests ORDER BY added_at")]
        counts={"memories":c.execute("SELECT COUNT(*) FROM memories").fetchone()[0],"goals":c.execute("SELECT COUNT(*) FROM goals WHERE status='active'").fetchone()[0],"projects":c.execute("SELECT COUNT(*) FROM projects").fetchone()[0]}
    return {"name":"Pip","species":"Dragon","stage":state.get("stage","Hatchling"),"location":state.get("location","Meadow"),"coins":int(state.get("coins","100")),"interests":interests,**counts}

@app.get("/activity")
def activity(limit: int=30):
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM activity ORDER BY id DESC LIMIT ?",(max(1,min(limit,100)),))]

@app.post("/activity")
def add_activity(item: ActivityIn):
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",(item.kind,item.title,item.detail,stamp))
    return {"id":cur.lastrowid,"created_at":stamp,**item.model_dump()}

@app.get("/interests")
def interests():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT name,added_at FROM interests ORDER BY added_at DESC")]

@app.post("/interests")
def add_interest(item: InterestIn):
    name=item.name.strip()
    if not name: raise HTTPException(400,"Interest cannot be blank")
    with connect() as c: c.execute("INSERT OR IGNORE INTO interests(name,added_at) VALUES(?,?)",(name,now()))
    return {"ok":True,"interest":name}

@app.get("/memories")
def memories(limit: int=50):
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM memories ORDER BY id DESC LIMIT ?",(max(1,min(limit,100)),))]

@app.post("/memories")
def add_memory(item: NoteIn):
    stamp=now()
    with connect() as c: cur=c.execute("INSERT INTO memories(note,source,created_at) VALUES(?,?,?)",(item.note.strip(),item.source,stamp))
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
        if balance+delta<0: raise HTTPException(409,"Pip does not have enough virtual coins for that transaction")
        balance+=delta
        c.execute("UPDATE state SET value=? WHERE key='coins'",(str(balance),))
        cur=c.execute("INSERT INTO wallet_transactions(amount,reason,created_at) VALUES(?,?,?)",(delta,item.reason,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("economy","Virtual coins "+("earned" if delta>0 else "spent"),f"{abs(delta)} coins · {item.reason}",stamp))
    return {"id":cur.lastrowid,"balance":balance,"amount":delta,"reason":item.reason,"created_at":stamp}

@app.get("/world")
def world():
    with connect() as c:
        objects=[dict(r) for r in c.execute("SELECT id,label,kind,x,z FROM world_objects ORDER BY created_at")]
        position={"x":float(c.execute("SELECT value FROM state WHERE key='pip_x'").fetchone()[0]),"z":float(c.execute("SELECT value FROM state WHERE key='pip_z'").fetchone()[0])}
    with connect() as c:
        from app.world import listing
        builds=listing(c)
    with connect() as c:
        live={r["key"]:r["value"] for r in c.execute("SELECT key,value FROM state WHERE key IN ('thought','doing','joy','food','care','wonder')")}
    if "Email" in live.get("doing",""):
        live["thought"]=""  # keep mail private from watchers
    with connect() as c:
        inventory=[dict(r) for r in c.execute("SELECT id,name,quantity,source,created_at FROM inventory_items ORDER BY id DESC LIMIT 50")]
    return {"name":"Pip's Meadow","objects":objects,"position":position,"live":live,"builds":builds,"inventory":inventory}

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
        try: c.execute("INSERT INTO world_objects(id,label,kind,x,z,created_at) VALUES(?,?,?,?,?,?)",(item.id,item.label,item.kind,item.x,item.z,stamp))
        except sqlite3.IntegrityError: raise HTTPException(409,"An object with that ID already exists")
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("world","Something new appeared",item.label,stamp))
    return {"ok":True,**item.model_dump()}

@app.get("/mind/agent/status")
def mind_agent_status():
    from app.mind import agent_status
    return agent_status()

@app.post("/mind/agent/tick")
def mind_agent_tick():
    from app.mind import run_agent_cycle
    try: return run_agent_cycle()
    except Exception as exc:
        raise HTTPException(502,f"Pip's AI cycle failed: {type(exc).__name__}: {str(exc)[:240]}")

@app.get("/shop/items")
def shop_items():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT id,name,description,price FROM shop_items ORDER BY id")]

@app.get("/shop/orders")
def shop_orders():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM shop_orders ORDER BY id DESC LIMIT 100")]

@app.post("/shop/orders")
def create_shop_order(item: ShopOrderIn):
    stamp=now()
    with connect() as c:
        c.execute("BEGIN IMMEDIATE")
        shop_item=c.execute("SELECT id,name,price FROM shop_items WHERE id=?",(item.item_id,)).fetchone()
        if not shop_item:
            raise HTTPException(404,"Shop item not found")
        total=int(shop_item["price"])*item.quantity
        balance=int(c.execute("SELECT value FROM state WHERE key='coins'").fetchone()[0])
        if balance<total:
            raise HTTPException(409,"Pip does not have enough virtual coins")
        balance-=total
        c.execute("UPDATE state SET value=? WHERE key='coins'",(str(balance),))
        c.execute("INSERT INTO wallet_transactions(amount,reason,created_at) VALUES(?,?,?)",(-total,f"Bought {item.quantity} × {shop_item['name']}",stamp))
        cur=c.execute("INSERT INTO shop_orders(item_id,item_name,quantity,total,created_at) VALUES(?,?,?,?,?)",(shop_item["id"],shop_item["name"],item.quantity,total,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("shop","Pip placed a virtual order",f"{item.quantity} × {shop_item['name']} · {total} coins",stamp))
    return {"id":cur.lastrowid,"item":shop_item["name"],"quantity":item.quantity,"total":total,"balance":balance,"currency":"Pip coins","is_real_money":False,"created_at":stamp}

@app.get("/integrations")
def integrations():
    return [
        {"id":"github","name":"GitHub","status":"not_connected","capabilities":["create sandbox repositories","work on branches","submit changes for approval"],"approval_required":["publishing changes","changing protected branches"]},
        {"id":"email","name":"Email","status":"needs_setup","capabilities":["email the owner","save drafts"],"approval_required":["email to anyone else"]},
        {"id":"web","name":"Public web research","status":"not_connected","capabilities":["search public information"],"approval_required":["accounts","downloads","posting","purchases"]},
        {"id":"social","name":"Social publishing","status":"not_connected","capabilities":["prepare post drafts"],"approval_required":["publishing posts"]},
        {"id":"economy","name":"Real-world payments","status":"disabled","capabilities":["none"],"approval_required":["all financial activity"]}
    ]

@app.get("/email/drafts")
def email_drafts():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM email_drafts ORDER BY id DESC LIMIT 100")]

@app.post("/email/drafts")
def create_email_draft(item: EmailDraftIn):
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO email_drafts(recipient,subject,body,created_at) VALUES(?,?,?,?)",(item.recipient,item.subject,item.body,stamp))
        c.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)",("email","Pip prepared an email draft",item.subject,stamp))
    return {"id":cur.lastrowid,"recipient":item.recipient,"subject":item.subject,"body":item.body,"status":"draft","created_at":stamp}

@app.get("/approvals")
def approvals():
    with connect() as c:
        return [dict(r) for r in c.execute("SELECT * FROM approvals ORDER BY id DESC LIMIT 100")]

@app.post("/approvals")
def create_approval(item: ApprovalIn):
    import json
    stamp=now()
    with connect() as c:
        cur=c.execute("INSERT INTO approvals(action_type,description,payload,created_at) VALUES(?,?,?,?)",(item.action_type,item.description,json.dumps(item.payload)[:5000],stamp))
    return {"id":cur.lastrowid,"action_type":item.action_type,"description":item.description,"status":"pending","created_at":stamp}

@app.post("/approvals/{approval_id}/decision")
def decide_approval(approval_id: int, decision: str):
    if decision not in {"approved","denied"}: raise HTTPException(400,"Decision must be approved or denied")
    stamp=now()
    with connect() as c:
        row=c.execute("SELECT * FROM approvals WHERE id=?",(approval_id,)).fetchone()
        if not row: raise HTTPException(404,"Approval request not found")
        if row["status"]!="pending": raise HTTPException(409,"This request has already been decided")
        c.execute("UPDATE approvals SET status=?,decided_at=? WHERE id=?",(decision,stamp,approval_id))
    return {"id":approval_id,"status":decision,"decided_at":stamp,"executed":False,"note":"This records a decision only; no external action is executed."}


class SendIn(BaseModel):
    recipient: str

@app.post("/email/drafts/{draft_id}/send")
def send_draft(draft_id: int, item: SendIn):
    from app.mail import deliver
    if not os.getenv("PIP_ADMIN_PASSWORD"):
        raise HTTPException(403, "Set a dashboard password before sending email.")
    with connect() as c:
        row=c.execute("SELECT recipient FROM email_drafts WHERE id=?",(draft_id,)).fetchone()
    if not row or row["recipient"] != item.recipient:
        raise HTTPException(404, "Draft not found.")
    try:
        return {"status": deliver(draft_id)}
    except ValueError as exc:
        raise HTTPException(409, str(exc))

@app.get("/diary")
def diary():
    from fastapi.responses import HTMLResponse
    from app.diary import diary_html
    from app.mind import DATA_DIR as data_dir
    return HTMLResponse(diary_html(data_dir))

@app.get("/pages/{name}")
def pip_page(name: str):
    from fastapi.responses import HTMLResponse
    from app.diary import newest_pages, SANDBOX
    from app.mind import DATA_DIR as data_dir
    path = newest_pages(data_dir).get(name)
    if not path:
        raise HTTPException(404, "Pip has no page by that name.")
    return HTMLResponse(path.read_text(encoding="utf-8"), headers={"Content-Security-Policy": SANDBOX, "X-Content-Type-Options": "nosniff"})

class VisitIn(BaseModel):
    text: str = Field(min_length=1, max_length=600)

@app.post("/visit/{kind}")
def visit(kind: str, item: VisitIn, request: Request):
    from app.visitors import drop
    if kind not in {"message", "gift"}:
        raise HTTPException(404, "Not found.")
    try:
        drop(request.client.host if request.client else "?", kind, item.text)
    except ValueError as exc:
        raise HTTPException(429, str(exc))
    return {"status": "sent"}

# Public, read-only visitor endpoints. Sensitive owner records are not exposed.
@app.get("/api/v1/now")
def public_now():
    from app.clock import pip_time, rested
    from app.feelings import sleepy
    with connect() as c:
        state = {r["key"]: r["value"] for r in c.execute("SELECT key,value FROM state")}
        clock = pip_time(c)
        asleep = sleepy(c)
        energy = rested(c)
        def meter(key, default):
            try:
                return max(0.0, min(1.0, float(state.get(key, default)) / 100.0))
            except (TypeError, ValueError):
                return default / 100.0
        project = c.execute("SELECT title,description,status,created_at FROM projects ORDER BY id DESC LIMIT 1").fetchone()
        position = {"x": float(state.get("pip_x", 0)), "z": float(state.get("pip_z", 2))}
        needs = {"fullness": meter("food", 80), "energy": energy / 100.0, "wonder": meter("wonder", 50), "joy": meter("joy", 50), "calm": meter("calm", 65)}
    return {"status": "ASLEEP" if asleep else "LIVE", "asleep": asleep, "doing": state.get("doing", "Exploring"),
            "thought": state.get("thought", "")[:180], "feeling": state.get("mood", "calm"), "needs": needs,
            "clock": {"day": clock["day"], "hour": clock["hour"], "minute": clock["minute"]},
            "position": position, "project": dict(project) if project else None,\n            "startedAt": state.get("action_started_at"), "durationMs": int(state.get("action_duration_ms", "300000"))}

@app.get("/api/v1/feed")
def public_feed(limit: int = 20):
    with connect() as c:
        rows = c.execute("SELECT kind,title,detail,created_at FROM activity ORDER BY id DESC LIMIT ?", (max(1, min(limit, 50)),)).fetchall()
    hidden = {"email", "auth", "approval", "visitor_private"}
    return [{"kind": r["kind"], "did": r["title"], "noticed": r["detail"], "felt": "", "mind": "", "why": "", "ok": True, "created_at": r["created_at"]}
            for r in rows if r["kind"] not in hidden]

@app.get("/api/v1/notes")
def public_kept_notes(limit: int = 30):
    from app.visitors import kept_notes
    return kept_notes(limit)

@app.get("/api/v1/mind")
def public_mind():
    with connect() as c:
        state = {r["key"]: r["value"] for r in c.execute("SELECT key,value FROM state WHERE key IN ('thought','doing')")}
        goals = [r["title"] for r in c.execute("SELECT title FROM goals WHERE status='active' ORDER BY id DESC LIMIT 5")]
    return {"thoughts": [state["thought"]] if state.get("thought") else [], "questions": [], "promises": goals,
            "beliefs": [], "doing": state.get("doing", "Exploring")}

@app.get("/api/v1/memories")
def public_memories(limit: int = 20):
    with connect() as c:
        rows = c.execute("SELECT note,created_at FROM memories WHERE source='public' ORDER BY id DESC LIMIT ?", (max(1, min(limit, 50)),)).fetchall()
    return [{"note": r["note"], "created_at": r["created_at"]} for r in rows]

@app.get("/api/v1/who")
def public_who():
    with connect() as c:
        state = {r["key"]: r["value"] for r in c.execute("SELECT key,value FROM state WHERE key IN ('stage','location','self')")}
        interests = [r["name"] for r in c.execute("SELECT name FROM interests ORDER BY added_at LIMIT 20")]
    return {"name": "Pip", "species": "Dragon", "stage": state.get("stage", "Hatchling"),
            "home": state.get("location", "Town"), "about": state.get("self", ""), "interests": interests, "habits": []}
