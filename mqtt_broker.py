import asyncio
from gmqtt import Server

IP = "127.0.0.1"
PORT = 1883

class MQTTBroker(Server):
    async def on_connect(self, client_id):
        print(f"Client connected: {client_id}")

    async def on_message(self, client_id, topic, payload, qos, properties):
        print(f"Message from {client_id}: {payload.decode()} on topic {topic}")

async def main():
    server = MQTTBroker("MyBroker")
    await server.start(IP, PORT)
    print(f"MQTT Broker running on {IP}:{PORT}")
    await asyncio.Event().wait()  # Keeps broker alive

if __name__ == "__main__":
    asyncio.run(main())
