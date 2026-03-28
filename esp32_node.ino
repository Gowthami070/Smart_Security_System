#include <WiFi.h>
#include <PubSubClient.h>
#include <ArduinoJson.h>

// --------------------------------------------------
// WiFi Credentials
// --------------------------------------------------
const char *WIFI_SSID = "YOUR_WIFI_NAME";
const char *WIFI_PASS = "YOUR_WIFI_PASSWORD";

// --------------------------------------------------
// MQTT Broker Settings
// --------------------------------------------------
const char *MQTT_BROKER = "192.168.1.7"; // Replace with your laptop IP
const int MQTT_PORT = 1883;
const char *MQTT_TOPIC = "mini_security/sensors";

// --------------------------------------------------
// Sensor Pins
// --------------------------------------------------
const int PIR_PIN = 14; // PIR motion sensor (digital)
const int LDR_PIN = 34; // LDR (light sensor) analog
const int MIC_PIN = 35; // Sound sensor analog

// Phone Presence (0 = no phone, 1 = phone detected)
// You can improve this later via WiFi RSSI scanning
int phone_present = 0;

WiFiClient espClient;
PubSubClient client(espClient);

// --------------------------------------------------
// Connect to WiFi
// --------------------------------------------------
void connectWiFi()
{
    Serial.print("Connecting to WiFi");
    WiFi.begin(WIFI_SSID, WIFI_PASS);

    while (WiFi.status() != WL_CONNECTED)
    {
        delay(500);
        Serial.print(".");
    }

    Serial.println("\nWiFi Connected!");
    Serial.print("IP Address: ");
    Serial.println(WiFi.localIP());
}

// --------------------------------------------------
// Connect to MQTT Broker
// --------------------------------------------------
void connectMQTT()
{
    while (!client.connected())
    {
        Serial.print("Connecting to MQTT...");
        if (client.connect("esp32_security_node"))
        {
            Serial.println("connected!");
        }
        else
        {
            Serial.print("failed, rc=");
            Serial.print(client.state());
            Serial.println(" retrying in 3 seconds...");
            delay(3000);
        }
    }
}

// --------------------------------------------------
// Setup
// --------------------------------------------------
void setup()
{
    Serial.begin(115200);
    pinMode(PIR_PIN, INPUT);

    connectWiFi();
    client.setServer(MQTT_BROKER, MQTT_PORT);
}

// --------------------------------------------------
// Loop — Read Sensors & Publish JSON
// --------------------------------------------------
void loop()
{

    if (!client.connected())
    {
        connectMQTT();
    }
    client.loop();

    // Read sensors
    int motion = digitalRead(PIR_PIN);
    int lightVal = analogRead(LDR_PIN);
    int soundVal = analogRead(MIC_PIN);

    // Create JSON object
    StaticJsonDocument<256> doc;
    doc["sensor_id"] = "esp32_node_1";
    doc["motion"] = motion;
    doc["noise"] = soundVal;
    doc["light"] = lightVal;
    doc["phone_present"] = phone_present;
    doc["timestamp"] = millis();

    char jsonBuffer[256];
    size_t len = serializeJson(doc, jsonBuffer);

    // Publish JSON to MQTT
    client.publish(MQTT_TOPIC, jsonBuffer, len);

    Serial.println("Sent:");
    Serial.println(jsonBuffer);

    delay(2000); // publish every 2 seconds
}
