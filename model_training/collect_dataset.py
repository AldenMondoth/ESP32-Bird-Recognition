#!/usr/bin/env python3
import os
import time
import datetime
from pathlib import Path
import cv2
import numpy as np
import websocket

# ================= Configuration =================
WS_URL = "ws://192.168.4.1/stream"  # Change path if your endpoint is /stream or different
BASE_DATASET_DIR = Path(__file__).resolve().parent / "dataset/train"

# Class mappings: Key pressed -> folder name
CLASS_MAPPINGS = {
    ord("b"): "bird",
    ord("h"): "hand_no_bird",
    ord("g"): "background",
}

# Auto-burst settings (hold/toggle burst saving)
BURST_INTERVAL_SEC = 0.25  # Save 1 frame every 250ms when burst mode is active
# =================================================

def ensure_directories():
    """Create class directories if they don't exist."""
    for class_name in CLASS_MAPPINGS.values():
        dir_path = BASE_DATASET_DIR / class_name
        dir_path.mkdir(parents=True, exist_ok=True)
    print(f"[*] Dataset root directory: {BASE_DATASET_DIR}")

def save_frame(frame, class_name):
    """Save an image frame with a timestamped filename."""
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
    filename = f"{class_name}_{timestamp}.jpg"
    target_path = BASE_DATASET_DIR / class_name / filename
    cv2.imwrite(str(target_path), frame)
    print(f"[SAVED] {class_name} -> {filename}")

def main():
    ensure_directories()

    print("\n--- Controls ---")
    print("  'b'   : Save single frame as 'bird'")
    print("  'n'   : Save single frame as 'no_bird'")
    print("  SPACE : Toggle continuous BURST mode (auto-save active class)")
    print("  '1'   : Set active class for burst to 'bird'")
    print("  '2'   : Set active class for burst to 'no_bird'")
    print("  '3'   : Set active class for burst to 'background'")
    print("  'q'   : Quit")
    print("----------------\n")

    print(f"Connecting to ESP32-S3 stream at {WS_URL}...")
    try:
        ws = websocket.create_connection(WS_URL, timeout=5)
        print("[+] Connected to WebSocket successfully!\n")
    except Exception as e:
        print(f"[-] Connection failed: {e}")
        print("    Ensure the ESP32 is plugged in and accessible at 192.168.4.1.")
        return

    burst_active = False
    active_burst_class = "bird"
    last_burst_save_time = 0.0
    frame_counter = 0

    try:
        while True:
            # Receive raw binary JPEG from ESP32
            opcode, data = ws.recv_data()
            if not data or len(data) == 0:
                continue

            # Decode JPEG buffer into OpenCV BGR image
            np_arr = np.frombuffer(data, dtype=np.uint8)
            frame = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)

            if frame is None:
                continue

            frame_counter += 1
            display_frame = frame.copy()

            # Handle burst mode capture
            current_time = time.time()
            if burst_active and (current_time - last_burst_save_time >= BURST_INTERVAL_SEC):
                save_frame(frame, active_burst_class)
                last_burst_save_time = current_time

            # Heads-Up Display (HUD) overlay
            status_text = f"Burst: {'ON (' + active_burst_class + ')' if burst_active else 'OFF'}"
            status_color = (0, 0, 255) if burst_active else (0, 255, 0)
            cv2.putText(display_frame, status_text, (10, 25), cv2.FONT_HERSHEY_SIMPLEX, 0.7, status_color, 2)
            cv2.putText(display_frame, f"Resolution: {frame.shape[1]}x{frame.shape[0]}", (10, 50),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

            cv2.imshow("ESP32-S3 Dataset Collector", display_frame)

            # Keyboard handler (1ms wait)
            key = cv2.waitKey(1) & 0xFF

            if key == ord("q") or key == 27:  # 'q' or ESC
                print("[*] Exiting...")
                break
            elif key in CLASS_MAPPINGS:
                # Instant manual single-frame capture
                target_class = CLASS_MAPPINGS[key]
                save_frame(frame, target_class)
            elif key == ord(" "):
                # Toggle burst recording
                burst_active = not burst_active
                print(f"[*] Burst mode: {'ACTIVE' if burst_active else 'STOPPED'}")
            elif key == ord("1"):
                active_burst_class = "bird"
                print(f"[*] Active burst class set to: {active_burst_class}")
            elif key == ord("2"):
                active_burst_class = "hand_no_bird"
                print(f"[*] Active burst class set to: {active_burst_class}")
            elif key == ord("3"):
                active_burst_class = "background"
                print(f"[*] Active burst class set to: {active_burst_class}")


    except KeyboardInterrupt:
        print("\nInterrupted by user.")
    except Exception as e:
        print(f"\n[-] Error in stream: {e}")
    finally:
        ws.close()
        cv2.destroyAllWindows()
        print("[+] Session closed.")

if __name__ == "__main__":
    main()
