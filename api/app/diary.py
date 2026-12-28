"""The owner's window: what Pip wrote and did, plus any pages he chose to make."""
from html import escape
from pathlib import Path
from app.mind import connect

# Pip's pages are sealed off: no network, no forms, no access to the dashboard login.
SANDBOX = ("sandbox allow-scripts; default-src 'none'; script-src 'unsafe-inline'; "
           "style-src 'unsafe-inline'; img-src data:; form-action 'none'")

def newest_pages(root: Path) -> dict[str, Path]:
    pages = {}
    for folder in (root / "workshop").glob("*"):
        versions = sorted(folder.glob("v*/index.html"), key=lambda p: int(p.parent.name[1:]))
        if versions:
            pages[folder.name] = versions[-1]
    return pages

def diary_html(root: Path) -> str:
    with connect() as db:
        rows = db.execute("SELECT kind,title,detail,created_at FROM activity ORDER BY id DESC LIMIT 300").fetchall()
    links = "".join(f'<li><a href="/pages/{escape(n)}">{escape(n)}</a></li>' for n in sorted(newest_pages(root)))
    entries, day = [], ""
    for r in rows:
        if r["created_at"][:10] != day:
            day = r["created_at"][:10]
            entries.append(f"<h2>{day}</h2>")
        more = f"<br><small>{escape(r['detail'])}</small>" if r["detail"] and r["detail"] != r["title"] else ""
        entries.append(f"<p><b>{r['created_at'][11:16]}</b> {escape(r['title'])}{more}</p>")
    return ("<!doctype html><meta charset=utf-8><meta name=viewport content='width=device-width'><title>Pip’s diary</title>"
            "<body style='font-family:sans-serif;max-width:640px;margin:auto;padding:16px;background:#fff;color:#16324f'><style>h1,a{color:#1668c7}h2{background:#cdeaff;padding:6px 10px;border-radius:8px}</style><h1>Pip’s diary</h1>"
            + (f"<h3>Pages Pip made</h3><ul>{links}</ul>" if links else "")
            + ("".join(entries) or "<p>Nothing yet.</p>") + "<p><small>Times are UTC.</small></p>")
