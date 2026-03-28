# app/helpers.py
import json
import queue
import threading
from pathlib import Path
from datetime import datetime
from typing import Any, Dict, Optional

from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# Global event queue shared between MQTT client and core security loop
_event_queue: "queue.Queue[Dict[str, Any]]" = queue.Queue()

# Thread-safe logging
_print_lock = threading.Lock()


def log(msg: str) -> None:
    """Thread-safe logger with timestamp."""
    with _print_lock:
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        print(f"[{timestamp}] {msg}")


def push_event(event: Dict[str, Any]) -> None:
    """Push sensor event into the event queue."""
    _event_queue.put(event)


def pop_event(timeout: float = 1.0) -> Optional[Dict[str, Any]]:
    """Retrieve event from queue or return None if empty."""
    try:
        return _event_queue.get(timeout=timeout)
    except queue.Empty:
        return None


def get_env(name: str, default: Optional[str] = None) -> Optional[str]:
    """Get environment variable from .env (with optional default)."""
    return os.getenv(name, default)


def ensure_logs_file() -> Path:
    """
    Ensures logs/secure_logs.csv exists.
    If not, creates it with a header row.
    """
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    path = logs_dir / "secure_logs.csv"

    # Create file with header if missing
    if not path.exists():
        path.write_text(
            "timestamp,intrusion,encrypted_payload\n",
            encoding="utf-8"
        )

    return path


def to_json(data: Dict[str, Any]) -> str:
    """Convert dict to JSON string."""
    return json.dumps(data, ensure_ascii=False)
