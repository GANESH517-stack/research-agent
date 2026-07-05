"""
utils/logger.py

Handles the human-in-the-loop confirmation log.
Nothing is written here unless the user has explicitly confirmed
via the Confirmation Node.
"""

import os
import json
from datetime import datetime
from typing import Dict, Any

LOG_FILE = os.getenv("LOG_FILE", "./logs/recommendations.json")


def _ensure_log_file():
    os.makedirs(os.path.dirname(LOG_FILE), exist_ok=True)
    if not os.path.exists(LOG_FILE):
        with open(LOG_FILE, "w", encoding="utf-8") as f:
            json.dump([], f)


def save_confirmed_action(record: Dict[str, Any]) -> None:
    """Appends a confirmed recommendation/action to the JSON log."""
    _ensure_log_file()
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)

    record["timestamp"] = datetime.now().isoformat(timespec="seconds")
    data.append(record)

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def read_log() -> list:
    _ensure_log_file()
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        return json.load(f)
