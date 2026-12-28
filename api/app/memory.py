"""Pip's finite memory: three small Markdown files that compete, fade and get rewritten in sleep."""
import re
from datetime import datetime, timezone
from itertools import combinations
from pathlib import Path

FILES = ("memory", "skills", "tools")
SLOTS, HALF_LIFE_DAYS, WORD_CAP, PAIR_CAP = 24, 21, 4, 2
LINE = re.compile(r"^- (.*) <!-- ([\d.]+) (\S+) -->$")
COMMON = set("that this with from have when what where they them then than were been into about some just like your their there which would could because very more".split())

def words(text: str) -> set[str]:
    return {w for w in re.findall(r"[a-z]{4,}", text.lower()) if w not in COMMON}

def load(root: Path) -> dict[str, list]:
    brain, now = {}, datetime.now(timezone.utc)
    for name in FILES:
        path, items = root / "brain" / f"{name}.md", []
        for line in path.read_text(encoding="utf-8").splitlines() if path.exists() else []:
            match = LINE.match(line)
            if match:
                text, strength, at = match.groups()
                days = (now - datetime.fromisoformat(at)).total_seconds() / 86400
                items.append({"text": text, "strength": float(strength) * 0.5 ** (max(0, days) / HALF_LIFE_DAYS)})
        brain[name] = items
    return brain

def save(root: Path, brain: dict):
    folder, at = root / "brain", datetime.now(timezone.utc).isoformat()
    folder.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        lines = [f"- {m['text']} <!-- {m['strength']:.3f} {at} -->" for m in brain[name]]
        (folder / f"{name}.md").write_text(f"# {name}\n" + "\n".join(lines) + "\n", encoding="utf-8")

def crowded(brain: dict, text: str) -> bool:
    others = [words(m["text"]) for items in brain.values() for m in items]
    new = words(text)
    return (any(sum(w in o for o in others) >= WORD_CAP for w in new)
            or any(sum(set(p) <= o for o in others) >= PAIR_CAP for p in combinations(sorted(new), 2)))

def consolidate(root: Path, entries) -> int:
    """entries: [{file, text, score 1-10, revises?}]. Returns how many were kept."""
    if not isinstance(entries, list) or not 1 <= len(entries) <= 40:
        raise ValueError("Sleeping needs 1 to 40 memories.")
    brain, kept = load(root), 0
    for entry in entries:
        name = entry.get("file")
        text = " ".join(str(entry.get("text", "")).replace("<!--", "").replace("-->", "").split())[:200]
        if name not in FILES or not text:
            continue
        score = max(1.0, min(10.0, float(entry.get("score", 5))))
        before = list(brain[name])
        old = str(entry.get("revises") or text)
        match = next((m for m in before if m["text"] == old), None)
        if match:  # reinforced or rewritten
            brain[name].remove(match)
            score = min(10.0, max(score, match["strength"] + 1))
        weakest = min(brain[name], key=lambda m: m["strength"], default=None)
        full = len(brain[name]) >= SLOTS
        if crowded(brain, text) or (full and score <= weakest["strength"]):
            brain[name] = before
            continue
        if full:
            brain[name].remove(weakest)
        brain[name].append({"text": text, "strength": score})
        kept += 1
    save(root, brain)
    return kept
