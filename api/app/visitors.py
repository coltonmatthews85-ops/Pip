"""Visitor mail and gifts. Everything from visitors is untrusted text. Gifts carry no price."""
import time
from app.mind import connect, stamp

GIFTS = ("apple", "ball", "book", "flower", "shiny stone")
_last: dict[str, float] = {}

def _table(db):
    db.execute("CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, text TEXT, status TEXT, created_at TEXT)")
    columns = {r["name"] for r in db.execute("PRAGMA table_info(visits)")}
    if "reply" not in columns:
        db.execute("ALTER TABLE visits ADD COLUMN reply TEXT NOT NULL DEFAULT ''")
    if "tag" not in columns:
        db.execute("ALTER TABLE visits ADD COLUMN tag TEXT NOT NULL DEFAULT 'an offering'")
    if "image_data" not in columns:
        db.execute("ALTER TABLE visits ADD COLUMN image_data TEXT NOT NULL DEFAULT ''")
    if "visitor_id" not in columns:
        db.execute("ALTER TABLE visits ADD COLUMN visitor_id TEXT NOT NULL DEFAULT ''")
    db.execute("CREATE TABLE IF NOT EXISTS visitor_actions (id INTEGER PRIMARY KEY AUTOINCREMENT, visitor_id TEXT NOT NULL, spot_id TEXT NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'new', reply TEXT NOT NULL DEFAULT '', created_at TEXT NOT NULL)")

def drop(who: str, kind: str, text: str, image_data: str = "", visitor_id: str = ""):
    text = " ".join(text.split())[:600]
    if not text and not image_data:
        raise ValueError("Add a note or a picture before sending.")
    if kind == "gift" and text not in GIFTS:
        raise ValueError("That cannot be sent.")
    if image_data and (len(image_data) > 700_000 or not image_data.startswith(("data:image/jpeg;base64,", "data:image/png;base64,", "data:image/webp;base64,"))):
        raise ValueError("That picture is too large or is not a supported image.")
    if time.time() - _last.get(who, 0) < 30:
        raise ValueError("Please wait a little before sending again.")
    with connect() as db:
        _table(db)
        if db.execute("SELECT COUNT(*) FROM visits WHERE status='new'").fetchone()[0] >= 50:
            raise ValueError("Pip's mailbox is full.")
        created_at = stamp()
        cur = db.execute("INSERT INTO visits(kind,text,image_data,visitor_id,status,created_at) VALUES(?,?,?,?, 'new',?)", (kind, text, image_data, visitor_id, created_at))
    _last[who] = time.time()
    return {"id": cur.lastrowid, "status": "new", "created_at": created_at}

def waiting() -> dict:
    with connect() as db:
        _table(db)
        mail = db.execute("SELECT id,text,image_data FROM visits WHERE kind='message' AND status='new' ORDER BY id LIMIT 3").fetchall()
        gifts = db.execute("SELECT id,text FROM visits WHERE kind='gift' AND status='new' ORDER BY id LIMIT 3").fetchall()
        actions = db.execute("SELECT id,spot_id,action,created_at FROM visitor_actions WHERE status='new' ORDER BY id LIMIT 5").fetchall()
    return {"messages": [dict(r) for r in mail], "gifts": [dict(r) for r in gifts], "actions": [dict(r) for r in actions]}

def mark_read(ids: list[int], reviews: list[dict] | None = None, action_reviews: list[dict] | None = None):
    decisions = {int(x.get("id")): x for x in (reviews or []) if isinstance(x, dict) and str(x.get("id", "")).isdigit()}
    with connect() as db:
        _table(db)
        for i in ids:
            review = decisions.get(int(i))
            if review is not None and isinstance(review.get("keep"), bool):
                keep = review["keep"]
                reply = " ".join(str(review.get("reply") or "").split())[:240] if keep else ""
                status = "kept" if keep else "declined"
                db.execute("UPDATE visits SET status=?,reply=?,tag='an offering from a visitor' WHERE id=? AND kind='message'", (status, reply, i))
                if keep:
                    db.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)", ("visitor_note", "Pip kept a visitor note", "An offering was added to Pip's public kept-notes page.", stamp()))
            else:
                db.execute("UPDATE visits SET status='read' WHERE id=? AND kind='message'", (i,))
            db.execute("INSERT OR REPLACE INTO state(key,value) VALUES('care','100')")
        action_decisions = {int(x.get("id")): x for x in (action_reviews or []) if isinstance(x, dict) and str(x.get("id", "")).isdigit()}
        for action_id, review in action_decisions.items():
            if not isinstance(review.get("keep"), bool):
                continue
            status = "kept" if review["keep"] else "declined"
            reply = " ".join(str(review.get("reply") or "").split())[:240] if review["keep"] else ""
            row = db.execute("SELECT action FROM visitor_actions WHERE id=? AND status='new'", (action_id,)).fetchone()
            if row:
                db.execute("UPDATE visitor_actions SET status=?,reply=? WHERE id=?", (status, reply, action_id))
                if status == "kept":
                    db.execute("INSERT INTO activity(kind,title,detail,created_at) VALUES(?,?,?,?)", ("visitor_action", "Pip kept a visitor idea", row["action"], stamp()))

def drop_action(visitor_id: str, spot_id: str, action: str) -> dict:
    allowed = {"Leave a tiny surprise", "Give Pip something fun to find", "Set up a bit of mischief"}
    if spot_id != "diner-till" or action not in allowed:
        raise ValueError("That visitor action is not available here.")
    with connect() as db:
        _table(db)
        today = stamp()[:10]
        used = db.execute("SELECT COUNT(*) FROM visitor_actions WHERE visitor_id=? AND created_at LIKE ?", (visitor_id, today + "%")).fetchone()[0]
        if used >= 3:
            raise ValueError("You've used today's three diner ideas. Come back tomorrow.")
        created_at = stamp()
        cur = db.execute("INSERT INTO visitor_actions(visitor_id,spot_id,action,status,created_at) VALUES(?,?,?,'new',?)", (visitor_id, spot_id, action, created_at))
        return {"id": cur.lastrowid, "spot_id": spot_id, "action": action, "status": "new", "created_at": created_at}

def visitor_actions(visitor_id: str, limit: int = 30) -> list[dict]:
    with connect() as db:
        _table(db)
        rows = db.execute("SELECT id,spot_id,action,status,reply,created_at FROM visitor_actions WHERE visitor_id=? ORDER BY id DESC LIMIT ?", (visitor_id, max(1, min(limit, 50)))).fetchall()
    return [dict(row) for row in rows]

def visitor_notes(visitor_id: str, limit: int = 30) -> list[dict]:
    with connect() as db:
        _table(db)
        rows = db.execute("SELECT id,kind,text,image_data,status,reply,tag,created_at FROM visits WHERE visitor_id=? AND kind='message' ORDER BY id DESC LIMIT ?", (visitor_id, max(1, min(limit, 50)))).fetchall()
    return [dict(row) for row in rows]

def kept_notes(limit: int = 30) -> list[dict]:
    with connect() as db:
        _table(db)
        rows = db.execute("SELECT id,text,image_data,reply,tag,created_at FROM visits WHERE kind='message' AND status='kept' ORDER BY id DESC LIMIT ?", (max(1, min(limit, 50)),)).fetchall()
    return [dict(row) for row in rows]

def judge(db, gift_id, keep: bool) -> str:
    _table(db)
    row = db.execute("SELECT text FROM visits WHERE id=? AND kind='gift' AND status='new'", (gift_id,)).fetchone()
    if not row:
        raise ValueError("There is no such gift.")
    db.execute("UPDATE visits SET status=? WHERE id=?", ("kept" if keep else "declined", gift_id))
    if keep:
        db.execute("CREATE TABLE IF NOT EXISTS inventory_items (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, quantity INTEGER NOT NULL DEFAULT 1, source TEXT NOT NULL, created_at TEXT NOT NULL)")
        db.execute("INSERT INTO inventory_items(name,quantity,source,created_at) VALUES(?,1,?,?)", (row["text"], "visitor offering", stamp()))
    db.execute("INSERT OR REPLACE INTO state(key,value) VALUES('care','100')")
    return f"Pip {'kept' if keep else 'passed on'} a {row['text']}"
