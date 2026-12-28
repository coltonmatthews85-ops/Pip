"""Visitor mail and gifts. Everything from visitors is untrusted text. Gifts carry no price."""
import time
from app.mind import connect, stamp

GIFTS = ("apple", "ball", "book", "flower", "shiny stone")
_last: dict[str, float] = {}

def _table(db):
    db.execute("CREATE TABLE IF NOT EXISTS visits (id INTEGER PRIMARY KEY AUTOINCREMENT, kind TEXT, text TEXT, status TEXT, created_at TEXT)")

def drop(who: str, kind: str, text: str):
    text = " ".join(text.split())[:600]
    if not text or (kind == "gift" and text not in GIFTS):
        raise ValueError("That cannot be sent.")
    if time.time() - _last.get(who, 0) < 30:
        raise ValueError("Please wait a little before sending again.")
    with connect() as db:
        _table(db)
        if db.execute("SELECT COUNT(*) FROM visits WHERE status='new'").fetchone()[0] >= 50:
            raise ValueError("Pip's mailbox is full.")
        db.execute("INSERT INTO visits(kind,text,status,created_at) VALUES(?,?,'new',?)", (kind, text, stamp()))
    _last[who] = time.time()

def waiting() -> dict:
    with connect() as db:
        _table(db)
        mail = db.execute("SELECT id,text FROM visits WHERE kind='message' AND status='new' ORDER BY id LIMIT 3").fetchall()
        gifts = db.execute("SELECT id,text FROM visits WHERE kind='gift' AND status='new' ORDER BY id LIMIT 3").fetchall()
    return {"messages": [dict(r) for r in mail], "gifts": [dict(r) for r in gifts]}

def mark_read(ids: list[int]):
    with connect() as db:
        _table(db)
        for i in ids:
            db.execute("UPDATE visits SET status='read' WHERE id=? AND kind='message'", (i,))
            db.execute("INSERT OR REPLACE INTO state(key,value) VALUES('care','100')")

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
