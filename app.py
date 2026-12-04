
import cv2
import time
import json
import re
import os
import tempfile
import threading

from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles        

from ultralytics import YOLO
from gemini import analyze_ppe


app = FastAPI()

# Load YOLO model
model = YOLO("yolo11n.pt")


# Camera variables
camera = None
camera_lock = threading.Lock()


# PPE analysis variables
ppe_results = None
person_detected = False
analysis_message = "Camera stopped"

last_analysis_time = 0
analysis_interval = 10
analysis_in_progress = False

state_lock = threading.Lock()


# Connect static folder
app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/", response_class=HTMLResponse)
def home():
    with open("static/index.html", "r", encoding="utf-8") as file:
        return file.read()


# Automatically select USB webcam or laptop webcam
def open_camera():

    # Try external USB cameras first
    for index in range(1, 5):

        cap = cv2.VideoCapture(index, cv2.CAP_DSHOW)

        if cap.isOpened():
            success, frame = cap.read()

            if success:
                print(f"USB webcam selected: Camera {index}")
                return cap

        cap.release()

    # If USB webcam is not available, use laptop camera
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

    if cap.isOpened():
        success, frame = cap.read()

        if success:
            print("Laptop webcam selected")
            return cap

    cap.release()

    print("No working camera found")
    return None


# Start camera
@app.post("/start")
def start_camera():

    global camera
    global analysis_message
    global ppe_results
    global last_analysis_time

    with camera_lock:

        if camera is None or not camera.isOpened():
            camera = open_camera()

        if camera is None:
            return {
                "success": False,
                "message": "Cannot access any camera"
            }

    with state_lock:
        ppe_results = None
        analysis_message = "Waiting for human..."
        last_analysis_time = 0

    return {
        "success": True,
        "message": "Camera started"
    }


# Stop camera
@app.post("/stop")
def stop_camera():

    global camera
    global analysis_message
    global ppe_results
    global person_detected

    with camera_lock:

        if camera is not None:
            camera.release()
            camera = None

    with state_lock:
        person_detected = False
        ppe_results = None
        analysis_message = "Camera stopped"

    return {
        "success": True,
        "message": "Camera stopped"
    }


# Analyze person image using Gemini in background
def run_gemini(image):

    global ppe_results
    global analysis_message
    global analysis_in_progress

    temp_path = None

    try:

        with tempfile.NamedTemporaryFile(
            suffix=".jpg",
            delete=False
        ) as temp_file:
            temp_path = temp_file.name

        cv2.imwrite(temp_path, image)

        response = analyze_ppe(temp_path)

        match = re.search(r"\{.*\}", response, re.DOTALL)

        if not match:
            raise ValueError("Gemini returned invalid JSON")

        result = json.loads(match.group())

        with state_lock:
            ppe_results = result
            analysis_message = "Analysis complete"

    except Exception as e:

        print("Gemini Error:", e)

        with state_lock:
            analysis_message = "Gemini analysis failed"

    finally:

        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)

        with state_lock:
            analysis_in_progress = False


# Generate live camera feed
def generate_frames():

    global person_detected
    global last_analysis_time
    global analysis_in_progress
    global analysis_message
    global ppe_results

    while True:

        with camera_lock:

            if camera is None or not camera.isOpened():
                break

            success, frame = camera.read()

        if not success:
            break

        # Detect objects using YOLO
        results = model(frame, verbose=False)

        person_found = False
        person_crop = None

        for result in results:

            for box in result.boxes:

                # COCO class 0 = person
                if int(box.cls[0]) == 0:

                    person_found = True

                    x1, y1, x2, y2 = map(
                        int,
                        box.xyxy[0]
                    )

                    h, w = frame.shape[:2]

                    x1 = max(0, x1)
                    y1 = max(0, y1)
                    x2 = min(w, x2)
                    y2 = min(h, y2)

                    crop = frame[y1:y2, x1:x2]

                    if crop.size > 0:
                        person_crop = crop.copy()

                    # Draw person bounding box
                    cv2.rectangle(
                        frame,
                        (x1, y1),
                        (x2, y2),
                        (0, 255, 0),
                        2
                    )

                    cv2.putText(
                        frame,
                        "Human Detected",
                        (x1, max(y1 - 10, 20)),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        0.7,
                        (0, 255, 0),
                        2
                    )

                    # Analyze only the first detected person
                    break

            if person_found:
                break

        # Update person detection status
        with state_lock:

            person_detected = person_found

            if not person_found:
                ppe_results = None
                analysis_message = "Waiting for human..."

        current_time = time.time()

        # Send image to Gemini every 10 seconds
        if (
            person_found
            and person_crop is not None
            and current_time - last_analysis_time >= analysis_interval
        ):

            with state_lock:

                can_analyze = not analysis_in_progress

                if can_analyze:
                    analysis_in_progress = True
                    analysis_message = "Gemini is analyzing..."

            if can_analyze:

                last_analysis_time = current_time

                threading.Thread(
                    target=run_gemini,
                    args=(person_crop,),
                    daemon=True
                ).start()

        # Display PPE results on camera
        with state_lock:

            current_results = (
                ppe_results.copy() if ppe_results else None
            )

            current_message = analysis_message

        if person_found and current_results:

            y = 40

            cv2.putText(
                frame,
                "PPE RESULTS",
                (20, y),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (255, 255, 0),
                2
            )

            for key in [
                "helmet",
                "safety_shoes",
                "gloves",
                "vest"
            ]:

                value = current_results.get(key, "Unknown")

                y += 30

                if value == "Detected":
                    color = (0, 255, 0)
                elif value == "Missing":
                    color = (0, 0, 255)
                else:
                    color = (0, 255, 255)

                cv2.putText(
                    frame,
                    f"{key}: {value}",
                    (20, y),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    color,
                    2
                )

        else:

            cv2.putText(
                frame,
                current_message,
                (20, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 255),
                2
            )

        # Convert frame to JPEG
        ret, buffer = cv2.imencode(".jpg", frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b"--frame\r\n"
            b"Content-Type: image/jpeg\r\n\r\n"
            + frame_bytes
            + b"\r\n"
        )


# Camera video endpoint
@app.get("/video_feed")
def video_feed():

    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


# Send results to frontend
@app.get("/status")
def get_status():

    with state_lock:

        return {
            "person_detected": person_detected,
            "ppe_results": ppe_results,
            "analysis_message": analysis_message
        }
