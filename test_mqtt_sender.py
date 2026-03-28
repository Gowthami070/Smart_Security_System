# test_mqtt_sender.py
import paho.mqtt.client as mqtt
import time
import json
import random

BROKER = "test.mosquitto.org"
TOPIC = "mini_security/sensor"

client = mqtt.Client()
client.connect(BROKER, 1883, 60)

print("Sending sensor data with guaranteed intrusions...")

count = 0

while True:
    count += 1

    # Force intrusion every 5th and 9th message
    if count % 5 == 0 or count % 9 == 0:
        event = {
            "sensor_id": "test_1",
            "motion": 1,
            "noise": random.randint(1600, 2000),
            "light": random.randint(1200, 1800),
            "phone_present": 0,   # 🚨 INTRUSION CONDITION
            "timestamp": time.time()
        }
        print("\n🚨 FORCED INTRUSION SENT:", event)

    else:
        # Normal data
        event = {
            "sensor_id": "test_1",
            "motion": random.randint(0, 1),
            "noise": random.randint(1000, 2500),
            "light": random.randint(800, 2000),
            "phone_present": 1,
            "timestamp": time.time()
        }
        print("Normal:", event)

    client.publish(TOPIC, json.dumps(event))
    time.sleep(1)
