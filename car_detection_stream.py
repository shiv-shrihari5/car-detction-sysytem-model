# car_detection_stream.py
import os
import sys
import cv2
import threading
import time
from flask import Flask, Response, jsonify

# === Setup ===
app = Flask(__name__)

# Ensure Haar cascade file exists
cascade_path = os.path.join(os.path.dirname(__file__), "cars.xml")
if not os.path.exists(cascade_path):
    print(f"❌ cars.xml not found at {cascade_path}")
    sys.exit(1)

car_cascade = cv2.CascadeClassifier(cascade_path)
if car_cascade.empty():
    print("❌ Failed to load cascade file (cars.xml)")
    sys.exit(1)

# CCTV sources (you can use rtsp/http/file paths)
CAM_SOURCES = {
    "cam1": "cctv1.mp4",
    "cam2": "cctv2.mp4",
    "cam3": "cctv1.mp4",
    "cam4": "cctv2.mp4",
    "cam5": "cctv1.mp4",
}

# Shared traffic data dictionary
traffic_data = {
    cam_id: {"count": 0, "status": "Loading"}
    for cam_id in CAM_SOURCES
}


# === Helper Functions ===
def traffic_level(count):
    if count < 10:
        return "Light"
    elif count < 25:
        return "Moderate"
    else:
        return "Heavy"


def process_camera(cam_id, source):
    cap = cv2.VideoCapture(source)
    if not cap.isOpened():
        print(f"⚠️ Could not open {source}")
        return

    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cars = car_cascade.detectMultiScale(gray, 1.1, 3)
        for (x, y, w, h) in cars:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        count = len(cars)
        traffic_data[cam_id] = {"count": count, "status": traffic_level(count)}

        time.sleep(0.2)


def generate_frames(cam_id, source):
    cap = cv2.VideoCapture(source)
    while True:
        ret, frame = cap.read()
        if not ret:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue

        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        cars = car_cascade.detectMultiScale(gray, 1.1, 3)
        for (x, y, w, h) in cars:
            cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

        # Encode frame to JPEG
        _, buffer = cv2.imencode(".jpg", frame)
        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n" + buffer.tobytes() + b"\r\n"
        )
        time.sleep(0.1)


# === Flask Routes ===
@app.route("/video/<cam_id>")
def video_feed(cam_id):
    if cam_id not in CAM_SOURCES:
        return "Invalid camera ID", 404
    return Response(
        generate_frames(cam_id, CAM_SOURCES[cam_id]),
        mimetype="multipart/x-mixed-replace; boundary=frame",
    )


@app.route("/traffic_data")
def get_data():
    return jsonify(traffic_data)


# === Start Camera Threads ===
for cam_id, src in CAM_SOURCES.items():
    t = threading.Thread(target=process_camera, args=(cam_id, src))
    t.daemon = True
    t.start()


# === Run Flask ===
if __name__ == "__main__":
    print("🚦 Starting multi-camera traffic server on http://localhost:5001")
    app.run(host="0.0.0.0", port=5001)
