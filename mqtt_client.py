# mqtt_client.py
import json
import paho.mqtt.client as mqtt
from app.core_logic import SecurityBrain
from app.helpers import log


brain = None  # will be assigned from run.py

BROKER = "test.mosquitto.org"
TOPIC = "mini_security/sensor"

def on_connect(client, userdata, flags, rc):
    if rc == 0:
        log(f"MQTT connected to {BROKER}:1883")
        client.subscribe(TOPIC)
        log(f"Subscribed to topic: {TOPIC}")
    else:
        log("Failed to connect to MQTT broker")

def on_message(client, userdata, msg):
    try:
        payload = json.loads(msg.payload.decode())
        log(f"MQTT Received: {payload}")

        if brain is not None:
            brain.add_event(payload)
        else:
            log("ERROR: SecurityBrain not initialized!")

    except Exception as e:
        log(f"MQTT message error: {e}")

def start_mqtt_listener(security_brain):
    """Start MQTT in a separate thread & attach ANN brain to it."""
    global brain
    brain = security_brain

    client = mqtt.Client()
    client.on_connect = on_connect
    client.on_message = on_message

    try:
        client.connect(BROKER, 1883, 60)
        client.loop_start()
        log("MQTT listener thread started.")
    except Exception as e:
        log(f"Failed to connect to MQTT broker: {e}")
