"""Pip's builds: instant. He can leave one unfinished, and replace or remove anything."""
import json

def table(db):
    db.execute("CREATE TABLE IF NOT EXISTS builds (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, pieces TEXT, created_at TEXT)")
    if "done" not in [r[1] for r in db.execute("PRAGMA table_info(builds)")]:
        db.execute("ALTER TABLE builds ADD COLUMN done INTEGER NOT NULL DEFAULT 1")

def add(db, name, pieces, created_at, done=True, code="", replace=""):
    table(db)
    if "code" not in [r[1] for r in db.execute("PRAGMA table_info(builds)")]:
        db.execute("ALTER TABLE builds ADD COLUMN code TEXT NOT NULL DEFAULT ''")
    if replace:  # redecorating: the old version goes only once the new code has worked
        remove(db, replace)
    db.execute("INSERT INTO builds(name,pieces,created_at,done,code) VALUES(?,?,?,?,?)",
               (name, json.dumps(pieces), created_at, int(done), code))

def source(db, target) -> str:
    kind, _, key = str(target).partition(":")
    row = db.execute("SELECT code FROM builds WHERE id=?", (key,)).fetchone() if kind == "build" else None
    if not row or not row["code"]:
        raise ValueError("There is no building code to open.")
    return row["code"]

def mark(db, target, done: bool):
    table(db)
    kind, _, key = str(target).partition(":")
    if kind != "build" or not db.execute("UPDATE builds SET done=? WHERE id=?", (int(done), key)).rowcount:
        raise ValueError("There is no such build.")

def remove(db, target) -> str:
    """target is 'build:3' or 'object:oak'."""
    table(db)
    kind, _, key = str(target).partition(":")
    sql = {"build": "DELETE FROM builds WHERE id=?", "object": "DELETE FROM world_objects WHERE id=?"}.get(kind)
    if not sql or not db.execute(sql, (key,)).rowcount:
        raise ValueError("There is nothing there to remove.")
    return str(target)

def listing(db) -> list[dict]:
    table(db)
    return [{"id": r["id"], "name": r["name"], "done": bool(r["done"]), "pieces": json.loads(r["pieces"])}
            for r in db.execute("SELECT * FROM builds ORDER BY id")]
