# ESP32 + BH1750 High-Lux Trigger Pipeline

This project reads light from a BH1750 on an ESP32 and triggers an n8n webhook when lux crosses the threshold.

## PCB

![Finished board](PCB/images/pcb-3d.png)

66 x 58 mm, 2 layers. ESP32 with USB-C and a socket for the GY-302 (BH1750) light sensor.

**Layer by layer** ([video](PCB/images/layer-by-layer.mp4))

![Layer by layer, from outline to finished board](PCB/images/layer-by-layer.gif)

| Top | Bottom |
|---|---|
| ![Top](PCB/images/pcb-top.png) | ![Bottom](PCB/images/pcb-bottom.png) |

[Build guide](PCB/README.md) · [Schematic](PCB/lux-trigger-schematic.pdf) · [Gerbers](PCB/fab/lux-trigger-gerbers.zip) · [Parts list](PCB/fab/lux-trigger-bom.csv) · [printable wall-mount case](PCB/enclosure)

These are computer renders. The board has not been built yet.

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
Copy `include/secrets.example.h` to `include/secrets.h` and set:
- `WIFI_SSID`
- `WIFI_PASSWORD`
- `WEBHOOK_URL`

Git ignores `secrets.h`, so your values stay on your computer.

In [src/main.cpp](src/main.cpp), change `THRESHOLD_LUX` if needed.

## Build and upload
Use PlatformIO for the ESP32 project.

## Notes
- If n8n is in test mode, the workflow usually must be actively listening to accept the request.
- The code uses HTTPS with `setInsecure()` so it can connect without installing a CA certificate.

## Trigger logic
- Trigger when lux rises to or above 200
- Reset once lux falls to 180 or below
- This prevents repeated spam while the light stays high
