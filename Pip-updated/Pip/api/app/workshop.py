"""Where Pip saves tools he writes. Files are checked first and never executed here."""
import ast
import json
import re
from pathlib import Path

ALLOWED = {".py", ".js", ".json", ".html", ".css", ".md"}

def check(files: dict[str, str]) -> list[str]:
    errors = [] if 0 < len(files) <= 20 else ["Send between 1 and 20 files."]
    for name, text in files.items():
        if not re.fullmatch(r"[a-z0-9_\-]+\.[a-z]+", name) or Path(name).suffix not in ALLOWED:
            errors.append(f"{name}: file name or type not allowed")
        if len(text) > 50_000:
            errors.append(f"{name}: too large")
        try:
            if name.endswith(".py"):
                ast.parse(text)
            elif name.endswith(".json"):
                json.loads(text)
        except (SyntaxError, ValueError) as exc:
            errors.append(f"{name}: {exc}")
    return errors

def save_tool(root: Path, tool: str, files: dict[str, str]) -> Path:
    if not re.fullmatch(r"[a-z0-9_\-]{1,40}", tool):
        raise ValueError("Bad tool name.")
    errors = check(files)
    if errors:
        raise ValueError("; ".join(errors))
    version = 1
    while (root / tool / f"v{version}").exists():
        version += 1
    target = root / tool / f"v{version}"  # old versions stay, so Pip can roll back
    target.mkdir(parents=True)
    for name, text in files.items():
        (target / name).write_text(text, encoding="utf-8")
    return target
