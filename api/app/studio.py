"""Lets Pip return to his work: reread it, keep notes on why, and track it in Git."""
import subprocess
from datetime import datetime, timezone
from pathlib import Path

def _latest(folder: Path) -> Path:
    return max(folder.glob("v*"), key=lambda p: int(p.name[1:]))

def projects(root: Path) -> list[dict]:
    folders = sorted((root / "workshop").glob("*/"), key=lambda f: f.stat().st_mtime, reverse=True)
    return [{"title": f.name, "version": _latest(f).name, "files": sorted(p.name for p in _latest(f).iterdir())}
            for f in folders if f.name != ".git" and any(f.glob("v*"))][:20]

def open_project(root: Path, title: str) -> str:
    known = {p["title"] for p in projects(root)}
    if title not in known:  # also stops paths like ../
        raise ValueError("You have no project by that name.")
    files = sorted(_latest(root / "workshop" / title).iterdir())
    return "\n".join(f"--- {p.name}\n{p.read_text(encoding='utf-8')}" for p in files)[:12000]

def record(root: Path, title: str, note: str):
    """Append his reasoning, then commit. Git is skipped if the server lacks it."""
    note = " ".join(note.split())[:500]
    workshop = root / "workshop"
    with open(workshop / "correspondence.md", "a", encoding="utf-8") as log:
        log.write(f"- {datetime.now(timezone.utc):%Y-%m-%d %H:%M} {title}: {note}\n")
    git = ["git", "-C", str(workshop), "-c", "user.name=Pip", "-c", "user.email=pip@localhost"]
    try:
        if not (workshop / ".git").exists():
            subprocess.run(["git", "init", "-q", str(workshop)], check=True, capture_output=True, timeout=30)
        subprocess.run(git + ["add", "-A"], check=True, capture_output=True, timeout=30)
        subprocess.run(git + ["commit", "-qm", f"{title}: {note or 'update'}"], check=True, capture_output=True, timeout=30)
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"Git history skipped: {type(exc).__name__}")
