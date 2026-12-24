import argparse
import os
import datetime as dt
import re
import time
from pathlib import Path

import cv2
import requests
import serial

THRESHOLD_RE = re.compile(r"\[STATE\] Threshold crossed at\s+([0-9]+(?:\.[0-9]+)?)\s+lux")
RESET_TEXT = "[STATE] Reset armed after lux dropped"


def capture_image(camera_index: int, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open webcam at index {camera_index}")

    ok, frame = cap.read()
    cap.release()

    if not ok or frame is None:
        raise RuntimeError("Failed to read frame from webcam")

    filename = f"esp32_trigger_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    image_path = output_dir / filename
    cv2.imwrite(str(image_path), frame)
    return image_path


def send_image(webhook_url: str, image_path: Path, lux: float) -> requests.Response:
    with image_path.open("rb") as f:
        files = {"image": (image_path.name, f, "image/jpeg")}
        data = {
            "lux": f"{lux:.2f}",
            "trigger": "highbeam_image",
            "source": "esp32_serial_bridge",
            "captured_at": dt.datetime.now().isoformat(),
        }
        response = requests.post(webhook_url, files=files, data=data, timeout=25)
    return response


def run_bridge(port: str, baud: int, camera_index: int, output_dir: Path, webhook_url: str) -> None:
    print(f"[BOOT] Opening serial: {port} @ {baud}")
    print(f"[BOOT] Webcam index: {camera_index}")
    print(f"[BOOT] Output dir: {output_dir}")
    print(f"[BOOT] Webhook: {webhook_url}")

    with serial.Serial(port, baudrate=baud, timeout=1) as ser:
        time.sleep(1.0)
        print("[READY] Listening for ESP32 threshold events...")

        armed = True

        while True:
            raw = ser.readline()
            if not raw:
                continue

            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue

            print(line)

            if RESET_TEXT in line:
                armed = True
                print("[STATE] Bridge re-armed after reset line")
                continue

            match = THRESHOLD_RE.search(line)
            if not match:
                continue

            lux = float(match.group(1))
            if not armed:
                print(f"[SKIP] Threshold seen ({lux:.2f}) but bridge not armed yet")
                continue

            armed = False
            print(f"[EVENT] Threshold detected from ESP32: lux={lux:.2f}")

            try:
                image_path = capture_image(camera_index, output_dir)
                print(f"[CAPTURE] Saved image: {image_path}")
            except Exception as e:
                print(f"[ERROR] Capture failed: {e}")
                continue

            try:
                resp = send_image(webhook_url, image_path, lux)
                print(f"[HTTP] Status: {resp.status_code}")
                print(f"[HTTP] Body: {resp.text}")
            except Exception as e:
                print(f"[ERROR] Webhook send failed: {e}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Listen to ESP32 serial logs, capture webcam on threshold, send image to webhook"
    )
    parser.add_argument("--port", default="/dev/ttyUSB0", help="Serial port for ESP32")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index")
    parser.add_argument("--out", default="test/captures", help="Folder to save captured images")
    parser.add_argument(
        "--webhook",
        default=os.environ.get("N8N_WEBHOOK_URL"),
        required="N8N_WEBHOOK_URL" not in os.environ,
        help="n8n webhook URL (or set N8N_WEBHOOK_URL)",
    )
    args = parser.parse_args()

    run_bridge(
        port=args.port,
        baud=args.baud,
        camera_index=args.camera,
        output_dir=Path(args.out),
        webhook_url=args.webhook,
    )


if __name__ == "__main__":
    main()
