"""Puts Pip's files in HIS OWN GitHub repo. Off unless a repo and token are set."""
import base64
import json
import os
import re
from urllib.error import HTTPError
from urllib.request import Request, urlopen

HOME_REPO = "coltonmatthews85-ops/pip"  # the repo that runs him is never a target
PRIVATE = re.compile(r"[\w.+-]+@[\w-]+\.\w+|sk-[\w-]{20,}|gh[pousr]_\w{20,}|github_pat_\w{20,}")

def _call(method: str, url: str, token: str, body=None) -> dict:
    request = Request(url, method=method, data=json.dumps(body).encode() if body else None,
                      headers={"Authorization": f"Bearer {token}", "Accept": "application/vnd.github+json", "User-Agent": "PipWorld"})
    with urlopen(request, timeout=30) as response:
        return json.load(response)

def publish(tool: str, files: dict[str, str]) -> str:
    repo, token = os.getenv("PIP_GITHUB_REPO", "").strip(), os.getenv("PIP_GITHUB_TOKEN", "").strip()
    if not (repo and token):
        return "kept at home"
    if not re.fullmatch(r"[\w.-]+/[\w.-]+", repo) or repo.lower() == HOME_REPO:
        return "blocked: use a separate repo for Pip"
    if any(PRIVATE.search(text) for text in files.values()):
        return "blocked: looks like it holds an email address or key"
    try:
        for name, text in files.items():  # names were already checked by the workshop
            url = f"https://api.github.com/repos/{repo}/contents/{tool}/{name}"
            body = {"message": f"Pip: {tool}/{name}", "content": base64.b64encode(text.encode()).decode()}
            try:
                body["sha"] = _call("GET", url, token)["sha"]
            except HTTPError as exc:
                if exc.code != 404:
                    raise
            _call("PUT", url, token, body)
    except OSError as exc:
        return f"publish failed: {type(exc).__name__}"
    return "published"
