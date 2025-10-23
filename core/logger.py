# core/loggr.py
from datetime import datetime
import os

LOG_FILE = "lordfx.log"

def log_action(action: str):
    """Log any user or bot action with a timestamp."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] {action}\n"

    # Ensure log file exists
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True) if "/" in LOG_FILE else None

    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_entry)
