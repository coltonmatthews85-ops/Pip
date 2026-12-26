"""Optional scheduler for Pip's transparent starter routines.

Run alongside the API: python -m app.worker
This does not call an LLM or browse the public internet.
"""
import time
import urllib.request

API = "http://127.0.0.1:8000"
INTERVAL_SECONDS = 15 * 60

def tick():
    req = urllib.request.Request(API + "/mind/tick", data=b"{}", headers={"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=10) as response:
        print(response.read().decode("utf-8"))

if __name__ == "__main__":
    print("Pip routine worker started. Press Ctrl+C to stop.")
    while True:
        try:
            tick()
        except Exception as exc:
            print(f"Routine skipped: {exc}")
        time.sleep(INTERVAL_SECONDS)
