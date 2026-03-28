# app/vault_security.py

import json
from datetime import datetime
from typing import Dict, Any
from pathlib import Path
import os

from cryptography.fernet import Fernet
from dotenv import load_dotenv

from app.helpers import log

load_dotenv()


# ------------------------------------------------
# 1️⃣ Load Fernet Key (REQUIRED)
# ------------------------------------------------
def load_key() -> Fernet:
    key = os.getenv("FERNET_KEY")

    if not key:
        raise RuntimeError("❌ FERNET_KEY missing in .env — cannot encrypt log data.")

    try:
        return Fernet(key.encode())
    except Exception as e:
        raise RuntimeError(f"❌ Invalid FERNET_KEY. Error: {e}")


FERNET = load_key()


# ------------------------------------------------
# 2️⃣ Ensure logs file exists
# ------------------------------------------------
def ensure_log_file() -> Path:
    logs_dir = Path("logs")
    logs_dir.mkdir(exist_ok=True)

    file_path = logs_dir / "secure_logs.csv"

    if not file_path.exists():
        log("🟡 Creating logs/secure_logs.csv ...")
        with file_path.open("w", encoding="utf-8") as f:
            f.write("timestamp,probability,intrusion,encrypted_payload\n")

    return file_path


# ------------------------------------------------
# 3️⃣ Remove sensitive identifiers
# ------------------------------------------------
def anonymize_event(event: Dict[str, Any]) -> Dict[str, Any]:
    safe = dict(event)
    safe.pop("sensor_id", None)
    safe.pop("device_id", None)
    return safe


# ------------------------------------------------
# 4️⃣ Encrypt payload
# ------------------------------------------------
def encrypt_payload(data: Dict[str, Any]) -> str:
    """Return fernet token as base64 string."""
    raw = json.dumps(data).encode()

    try:
        token = FERNET.encrypt(raw)
    except Exception as e:
        log(f"❌ Encryption failed: {e}")
        raise

    return token.decode()  # IMPORTANT: dashboard expects this format


# ------------------------------------------------
# 5️⃣ MAIN SECURE LOGGING PIPELINE
# ------------------------------------------------
def log_secure_event(event: Dict[str, Any], intrusion: int) -> None:
    try:
        file_path = ensure_log_file()

        anon = anonymize_event(event)

        # attach AI probability if exists
        probability = float(event.get("probability", 0))

        encrypted = encrypt_payload(anon)

        timestamp = datetime.utcnow().isoformat()

        # write correct CSV format
        line = f"{timestamp},{probability},{intrusion},{encrypted}\n"

        with file_path.open("a", encoding="utf-8") as f:
            f.write(line)

        log(f"✅ Secure log written. Intrusion={intrusion}, prob={probability}")

    except Exception as e:
        log(f"❌ Vault logging failed: {e}")


