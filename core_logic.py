# core_logic.py
# Decision Engine + Deep ANN Detector

import json
from queue import Queue
from datetime import datetime
from threading import Thread

from app.detector_dl import DeepANNDetector
from app.vault_security import log_secure_event
from app.helpers import log

# 🔥 UI kosam intrusion events store
recent_events = []


class SecurityBrain:
    def __init__(self):
        self.event_queue = Queue()
        self.detector = DeepANNDetector()   # ANN model
        log("SecurityBrain initialized with ANN Detector.")

    def add_event(self, event: dict):
        """Add incoming sensor event to queue."""
        self.event_queue.put(event)

    def run(self):
        """Continuously process sensor events."""
        log("Security engine loop started.")

        while True:
            event = self.event_queue.get()
            try:
                intrusion = self.process_event(event)

                # 🔐 Secure encrypted logging
                log_secure_event(event, intrusion)

                # 🔥 IF intrusion → store for UI
                if intrusion == 1:
                    recent_events.append({
                        "sensor_id": event.get("sensor_id", "UNKNOWN"),
                        "timestamp": event.get("timestamp", datetime.now().isoformat()),
                        "motion": event.get("motion"),
                        "noise": event.get("noise"),
                        "light": event.get("light"),
                        "phone_present": event.get("phone_present"),
                        "probability": event.get("probability"),
                        "status": "INTRUSION"
                    })

            except Exception as e:
                log(f"❌ Error in SecurityBrain: {e}")

    def process_event(self, event: dict) -> int:
        motion = int(event.get("motion", 0))
        noise = float(event.get("noise", 0))
        light = float(event.get("light", 0))
        phone_present = int(event.get("phone_present", 0))

        # AI prediction + explanation
        probability, importance = self.detector.predict_with_explanation(
            motion, noise, light, phone_present
        )

        intrusion = 1 if probability >= 0.5 else 0

        # save explanation inside event
        event["probability"] = probability
        event["explanation"] = importance

        log_secure_event(event, intrusion)

        return intrusion



def get_recent_events():
    """Used by UI dashboard"""
    return recent_events


def start_security_engine(security_brain: SecurityBrain):
    thread = Thread(target=security_brain.run, daemon=True)
    thread.start()
    log("Security engine thread started.")
