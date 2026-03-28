# app/run.py
"""
Main entry point for backend:
- Starts MQTT listener
- Starts security engine
- Keeps process alive
"""

import time

from app.core_logic import SecurityBrain, start_security_engine
from app.mqtt_client import start_mqtt_listener
from app.helpers import log


from dotenv import load_dotenv
load_dotenv()


def main():
    print("Starting Mini Security System backend...")

    # Create core brain
    security_brain = SecurityBrain()

    # Start engine
    start_security_engine(security_brain)

    # Start MQTT listener
    start_mqtt_listener(security_brain)

    print("Mini Security System backend is running.")

    while True:
        time.sleep(1)


if __name__ == "__main__":
    main()
