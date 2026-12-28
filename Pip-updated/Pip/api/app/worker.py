"""Run Pip's AI decision loop as a separate long-lived process.

Start the API and this worker as two separate services. The worker is idle unless
PIP_AGENT_ENABLED=true and OPENAI_API_KEY is configured.
"""
import os
import time
from app.feelings import current
from app.life import tick
from app.mind import DATA_DIR, connect, run_agent_cycle

INTERVAL = max(4, int(os.getenv("PIP_AGENT_INTERVAL_SECONDS", "900")))

if __name__ == "__main__":
    print(f"Pip mind worker starting; interval={INTERVAL}s")
    for name in ("memory", "skills", "tools", "daily_log"):  # blank files on first boot
        path = DATA_DIR / "brain" / f"{name}.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        if not path.exists():
            path.write_text(f"# {name}\n", encoding="utf-8")
    next_thought = 0.0
    while True:
        try:
            tick(2.0)
            if time.monotonic() >= next_thought:
                with connect() as db:
                    energy = current(db)["energy"]
                # excited Pip thinks sooner, calm Pip later (0.5x to 1.5x); the daily cap still applies
                next_thought = time.monotonic() + INTERVAL * (1.5 - energy / 100)
                print(run_agent_cycle())
        except Exception as exc:
            print(f"Pip cycle failed: {type(exc).__name__}: {exc}")
        time.sleep(2)
