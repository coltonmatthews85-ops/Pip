"""One command for a single server such as Wispbyte: API plus worker."""
import os
import subprocess
import sys

worker = subprocess.Popen([sys.executable, "-m", "app.worker"])
try:
    port = os.getenv("SERVER_PORT", "8000")
    subprocess.run([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", port])
finally:
    worker.terminate()
