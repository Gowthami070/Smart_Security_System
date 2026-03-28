import json
import time
import paho.mqtt.publish as publish

event = {
    "sensor_id": "test_1",
    "motion": 1,
    "noise": 2200,
    "light": 1300,
    "phone_present": 0,
    "timestamp": time.time()
}

publish.single(
    topic="mini_security/sensor",
    payload=json.dumps(event),
    hostname="test.mosquitto.org",
    port=1883
)

print("🔥 Intrusion test event sent!")
