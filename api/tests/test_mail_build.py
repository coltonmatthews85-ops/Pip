from app import mail
from app.main import init_db, world
from app.mind import _apply

def test_owner_is_sent_others_wait(monkeypatch):
    init_db()
    sent = []
    monkeypatch.setenv("PIP_OWNER_EMAIL", "owner@example.com")
    monkeypatch.setattr(mail, "smtp_send", lambda to, s, b: sent.append(to))
    assert mail.pip_email("", "Hi", "I built a wall") == "sent"
    assert mail.pip_email("stranger@example.com", "Hi", "Hello") == "needs_approval"
    assert sent == ["owner@example.com"]

def test_pip_builds_pieces():
    init_db()
    before = len(world()["builds"])
    _apply({"type": "build", "title": "wall", "code": "box(1, 0, 1, 2, 2, 0.2, '#d8bd91')"})
    assert len(world()["builds"]) == before + 1
