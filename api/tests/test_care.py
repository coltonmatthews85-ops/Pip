from app.feelings import mood

def test_care_only_counts_when_public(monkeypatch):
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "false")
    assert mood([80, 80], 0) == 80
    monkeypatch.setenv("PIP_PUBLIC_VIEW", "true")
    assert mood([80, 80], 20) == 60
