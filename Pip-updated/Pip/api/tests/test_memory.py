from app.memory import consolidate, load

def test_memory_is_capped_revisable_and_not_fixated(tmp_path):
    entry = lambda text, score=5, **more: {"file": "memory", "text": text, "score": score, **more}
    for i in range(6):
        consolidate(tmp_path, [entry(f"planes {'abcdefg'[i] * 5}")])
    assert len(load(tmp_path)["memory"]) == 4
    letters = "abcdefghijklmnopqrstuvwxyz"
    consolidate(tmp_path, [entry(c * 6) for c in letters])
    assert len(load(tmp_path)["memory"]) == 24
    assert consolidate(tmp_path, [entry("zebra", 1)]) == 0
    assert consolidate(tmp_path, [entry("volcano", 9, revises="aaaaaa")]) == 1
    texts = [m["text"] for m in load(tmp_path)["memory"]]
    assert "volcano" in texts and "aaaaaa" not in texts
