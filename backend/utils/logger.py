import json
import os
from datetime import datetime

LOG_FILE = "backend/logs/violations.json"

# Keep track of already logged violations (in-memory)
_logged_events = set()

def log_violation(user_id, violation, evidence_path=None):
    """
    Logs a violation ONLY ONCE per session per violation type.
    Prevents duplicate logging and reduces disk I/O.
    """

    key = (user_id, violation)

    # Prevent duplicate logs
    if key in _logged_events:
        return

    _logged_events.add(key)

    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)

    # Load existing data safely
    if not os.path.exists(LOG_FILE) or os.path.getsize(LOG_FILE) == 0:
        data = []
    else:
        try:
            with open(LOG_FILE, "r") as f:
                data = json.load(f)
        except json.JSONDecodeError:
            data = []

    entry = {
        "user_id": user_id,
        "violation": violation,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "evidence": evidence_path
    }

    data.append(entry)

    with open(LOG_FILE, "w") as f:
        json.dump(data, f, indent=4)
