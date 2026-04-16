#include <Arduino.h>
#include <BH1750.h>
#include <HTTPClient.h>
#include <WiFi.h>
#include <WiFiClientSecure.h>
#include <Wire.h>

constexpr uint8_t SDA_PIN = 21;
constexpr uint8_t SCL_PIN = 22;

constexpr float THRESHOLD_LUX = 200.0f;
constexpr float RESET_LUX = 180.0f;
constexpr unsigned long SAMPLE_INTERVAL_MS = 500;
constexpr unsigned long WIFI_RETRY_MS = 10000;
constexpr unsigned long SENSOR_RETRY_MS = 3000;

const char *WIFI_SSID = "Vardhan";
const char *WIFI_PASSWORD = "nvidia@69";
const char *WEBHOOK_URL = "https://koushik9964.app.n8n.cloud/webhook/4f152701-a5e0-4e96-b3ca-7e685cf1594c";

BH1750 lightMeter;
bool sensorReady = false;
bool triggerLatched = false;
bool i2cStarted = false;
unsigned long lastSampleMs = 0;
unsigned long lastWiFiRetryMs = 0;
unsigned long lastSensorRetryMs = 0;

void logLine(const char *tag, const String &message) {
  Serial.print('[');
  Serial.print(tag);
  Serial.print("] ");
  Serial.println(message);
}

bool connectWiFi() {
  logLine("WIFI", String("Connecting to ") + WIFI_SSID);
  WiFi.mode(WIFI_STA);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);

  const unsigned long start = millis();
  while (WiFi.status() != WL_CONNECTED && millis() - start < 20000) {
    delay(500);
    Serial.print('.');
  }
  Serial.println();

  if (WiFi.status() == WL_CONNECTED) {
    logLine("WIFI", String("Connected, IP=") + WiFi.localIP().toString());
    return true;
  }

  logLine("WIFI", String("Failed, status=") + WiFi.status());
  return false;
}

bool initSensor() {
  if (!i2cStarted) {
    logLine("I2C", String("Starting on SDA=") + SDA_PIN + ", SCL=" + SCL_PIN);
    Wire.begin(SDA_PIN, SCL_PIN);
    Wire.setClock(100000);
    i2cStarted = true;
    delay(200);
  }

  if (!lightMeter.begin()) {
    logLine("SENSOR", "BH1750 not detected or init failed");
    return false;
  }

  logLine("SENSOR", "BH1750 ready");
  return true;
}

bool sendTrigger(float lux) {
  WiFiClientSecure client;
  client.setInsecure();

  HTTPClient http;
  String url = String(WEBHOOK_URL);
  String payload = String("{\"lux\":") + String(lux, 2) + ",\"trigger\":\"highbeam\"}";
  logLine("HTTP", String("POST ") + url);
  logLine("HTTP", String("Payload: ") + payload);

  if (!http.begin(client, url)) {
    logLine("HTTP", "Unable to start HTTPS request");
    return false;
  }

  http.setTimeout(15000);
  http.addHeader("Content-Type", "application/json");
  int code = http.POST(payload);
  String body = http.getString();
  http.end();

  if (code > 0) {
    logLine("HTTP", String("Response code=") + code);
    if (body.length() > 0) {
      logLine("HTTP", String("Body: ") + body);
    }
    return true;
  }

  logLine("HTTP", String("Request failed: ") + http.errorToString(code));
  if (body.length() > 0) {
    logLine("HTTP", String("Body: ") + body);
  }
  return false;
}

void setup() {
  Serial.begin(115200);
  delay(1000);
  Serial.println();
  logLine("BOOT", "ESP32 BH1750 trigger starting");

  connectWiFi();
  sensorReady = initSensor();
  lastSampleMs = millis();
}

void loop() {
  const unsigned long now = millis();

  if (WiFi.status() != WL_CONNECTED && now - lastWiFiRetryMs >= WIFI_RETRY_MS) {
    lastWiFiRetryMs = now;
    connectWiFi();
  }

  if (!sensorReady && now - lastSensorRetryMs >= SENSOR_RETRY_MS) {
    lastSensorRetryMs = now;
    sensorReady = initSensor();
  }

  if (!sensorReady || now - lastSampleMs < SAMPLE_INTERVAL_MS) {
    delay(20);
    return;
  }

  lastSampleMs = now;
  float lux = lightMeter.readLightLevel();

  if (lux < 0) {
    delay(25);
    lux = lightMeter.readLightLevel();
  }

  if (lux < 0) {
    logLine("SENSOR", "Read failed (retry exhausted)");
    sensorReady = false;
    return;
  }

  logLine("SENSOR", String("Lux=") + String(lux, 2));

  if (!triggerLatched && lux >= THRESHOLD_LUX) {
    logLine("STATE", String("Threshold crossed at ") + String(lux, 2) + " lux");
    if (WiFi.status() == WL_CONNECTED) {
      if (sendTrigger(lux)) {
        triggerLatched = true;
        logLine("STATE", "Trigger sent successfully");
      } else {
        logLine("STATE", "Trigger failed");
      }
    } else {
      logLine("WIFI", "Not connected, trigger skipped");
    }
  }

  if (triggerLatched && lux <= RESET_LUX) {
    triggerLatched = false;
    logLine("STATE", "Reset armed after lux dropped");
  }
}
