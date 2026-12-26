"""Run Pip's AI decision loop as a separate long-lived process.

Start the API and this worker as two separate services. The worker is idle unless
PIP_AGENT_ENABLED=true and OPENAI_API_KEY is configured.
"""
import os
import time
from app.mind import run_agent_cycle

INTERVAL = max(300, int(os.getenv("PIP_AGENT_INTERVAL_SECONDS", "900")))

if __name__ == "__main__":
    print(f"Pip mind worker starting; interval={INTERVAL}s")
    while True:
        try:
            print(run_agent_cycle())
        except KeyboardInterrupt:
            raise
        except Exception as exc:
            print(f"Pip cycle failed: {type(exc).__name__}: {exc}")
        time.sleep(INTERVAL)
