# ESP32 + BH1750 High-Lux Trigger Pipeline

This project reads light from a BH1750 on an ESP32 and triggers an n8n webhook when lux crosses the threshold.

## What it does
- Reads BH1750 via I2C on ESP32
- Watches for lux >= 200
- Sends a HTTPS request to your n8n webhook
- Retriggers only after lux drops below the reset level

## Wiring
- BH1750 VCC -> ESP32 3V3
- BH1750 GND -> ESP32 GND
- BH1750 SDA -> ESP32 GPIO21
- BH1750 SCL -> ESP32 GPIO22

## Edit these values
In [src/main.cpp](src/main.cpp):
- `WIFI_SSID`
- `WIFI_PASSWORD`
- `THRESHOLD_LUX` if needed

## Build and upload
Use PlatformIO for the ESP32 project.

## Notes
- The webhook URL is already set to your n8n test webhook.
- If n8n is in test mode, the workflow usually must be actively listening to accept the request.
- The code uses HTTPS with `setInsecure()` so it can connect without installing a CA certificate.

## Trigger logic
- Trigger when lux rises to or above 200
- Reset once lux falls to 180 or below
- This prevents repeated spam while the light stays high
