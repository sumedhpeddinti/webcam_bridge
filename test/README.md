# Webcam Capture Test

This folder is for webcam-only testing without Flask.

## Files
- `webcam_capture_test.py`: captures one image from webcam and optionally sends it to a webhook.
- `esp32_webcam_bridge.py`: listens to ESP32 serial logs. When ESP32 prints threshold crossed (`>=200`), it captures webcam image and sends that image to webhook.

## Install deps
```bash
pip install opencv-python requests
```

or

```bash
pip install -r test/requirements.txt
```

## Capture only
```bash
python test/webcam_capture_test.py --camera 0 --out test/captures
```

## Capture + send to n8n webhook
```bash
python test/webcam_capture_test.py \
  --camera 0 \
  --out test/captures \
  --lux 250 \
  --webhook "https://koushik9964.app.n8n.cloud/webhook/4f152701-a5e0-4e96-b3ca-7e685cf1594c"
```

## ESP32-triggered webcam capture (no Flask)

This mode watches ESP32 serial logs and triggers capture automatically.

1. Upload and run ESP32 firmware first.
2. Make sure no other serial monitor is using `/dev/ttyUSB0`.
3. Run bridge:

```bash
python test/esp32_webcam_bridge.py \
  --port /dev/ttyUSB0 \
  --baud 115200 \
  --camera 0 \
  --out test/captures \
  --webhook "https://koushik9964.app.n8n.cloud/webhook/4f152701-a5e0-4e96-b3ca-7e685cf1594c"
```

Behavior:
- On ESP log: `[STATE] Threshold crossed at ... lux` -> capture image + send to webhook.
- On ESP log: `[STATE] Reset armed after lux dropped` -> bridge re-arms for next event.
