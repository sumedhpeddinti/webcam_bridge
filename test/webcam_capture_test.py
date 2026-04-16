import argparse
import datetime as dt
import os
from pathlib import Path

import cv2
import requests


def capture_image(camera_index: int, output_dir: Path) -> Path:
    output_dir.mkdir(parents=True, exist_ok=True)

    cap = cv2.VideoCapture(camera_index)
    if not cap.isOpened():
        raise RuntimeError(f"Could not open webcam at index {camera_index}")

    ok, frame = cap.read()
    cap.release()

    if not ok or frame is None:
        raise RuntimeError("Failed to read frame from webcam")

    filename = f"capture_{dt.datetime.now().strftime('%Y%m%d_%H%M%S')}.jpg"
    output_path = output_dir / filename
    cv2.imwrite(str(output_path), frame)
    return output_path


def send_to_webhook(image_path: Path, webhook_url: str, lux: float) -> requests.Response:
    with image_path.open("rb") as f:
        files = {"image": (image_path.name, f, "image/jpeg")}
        data = {"lux": str(lux), "trigger": "highbeam_test"}
        response = requests.post(webhook_url, files=files, data=data, timeout=20)
    return response


def main() -> None:
    parser = argparse.ArgumentParser(description="Capture webcam image and optionally send to webhook")
    parser.add_argument("--camera", type=int, default=0, help="Webcam index (default: 0)")
    parser.add_argument("--out", default="captures", help="Output folder for captured images")
    parser.add_argument("--lux", type=float, default=200.0, help="Lux value to include with webhook data")
    parser.add_argument("--webhook", default="", help="Webhook URL (optional)")
    args = parser.parse_args()

    output_dir = Path(args.out)
    image_path = capture_image(args.camera, output_dir)
    print(f"[OK] Image saved: {image_path}")

    if args.webhook:
        print(f"[HTTP] Sending to webhook: {args.webhook}")
        resp = send_to_webhook(image_path, args.webhook, args.lux)
        print(f"[HTTP] Status: {resp.status_code}")
        print(f"[HTTP] Body: {resp.text}")
    else:
        print("[INFO] No webhook provided. Capture test only.")


if __name__ == "__main__":
    main()
