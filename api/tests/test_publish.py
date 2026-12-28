from app import publish as p

def test_publish_is_off_guarded_and_works(monkeypatch):
    monkeypatch.delenv("PIP_GITHUB_REPO", raising=False)
    assert p.publish("a", {"index.html": "hi"}) == "kept at home"
    monkeypatch.setenv("PIP_GITHUB_TOKEN", "t")
    monkeypatch.setenv("PIP_GITHUB_REPO", "coltonmatthews85-ops/Pip")
    assert p.publish("a", {"index.html": "hi"}).startswith("blocked")
    monkeypatch.setenv("PIP_GITHUB_REPO", "someone/pips-house")
    assert p.publish("a", {"index.html": "me@example.com"}).startswith("blocked")
    calls = []
    monkeypatch.setattr(p, "_call", lambda method, *a: calls.append(method) or {"sha": "1"})
    assert p.publish("a", {"index.html": "hi"}) == "published"
    assert calls == ["GET", "PUT"]
