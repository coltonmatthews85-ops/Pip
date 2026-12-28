"""Runs Pip's scripts ONLY inside a throwaway Docker container. No container, no running."""
import os
import subprocess
import uuid
from pathlib import Path
from app.studio import _latest, projects

IMAGES = {".py": ("python:3.12-slim", "python"), ".js": ("node:22-slim", "node")}

def command(folder: Path, file: str, name: str) -> list[str]:
    image, runner = IMAGES[Path(file).suffix]
    return ["docker", "run", "--rm", "--name", name, "--network", "none", "--read-only",
            "--cap-drop", "ALL", "--security-opt", "no-new-privileges", "--user", "65534:65534",
            "--memory", "128m", "--memory-swap", "128m", "--cpus", "0.5", "--pids-limit", "64",
            "--ulimit", "fsize=1000000", "-v", f"{folder.resolve()}:/app:ro", "-w", "/app",
            image, "timeout", "10", runner, file]

def run_script(root: Path, title: str, file: str) -> str:
    if os.getenv("PIP_CODE_RUNNER") != "docker":
        raise ValueError("Running code is switched off on this server.")
    project = next((p for p in projects(root) if p["title"] == title), None)
    if not project or file not in project["files"] or Path(file).suffix not in IMAGES:
        raise ValueError("Pick a .py or .js file from one of your projects.")
    name = "pip-" + uuid.uuid4().hex[:12]
    out = root / f"{name}.log"
    try:
        with open(out, "wb") as log:  # a file, so endless printing can't fill memory
            done = subprocess.run(command(_latest(root / "workshop" / title), file, name),
                                  stdout=log, stderr=subprocess.STDOUT, timeout=60)
        with open(out, "rb") as log:
            text = log.read(4000).decode("utf-8", "replace")
        return f"{title}/{file} exit code {done.returncode}\n{text}"
    except (OSError, subprocess.TimeoutExpired) as exc:
        subprocess.run(["docker", "kill", name], capture_output=True, check=False) if not isinstance(exc, FileNotFoundError) else None
        raise ValueError(f"The sandbox failed: {type(exc).__name__}")
    finally:
        out.unlink(missing_ok=True)
