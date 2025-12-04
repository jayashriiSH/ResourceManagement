from fastapi import FastAPI
from fastapi.responses import StreamingResponse, PlainTextResponse
from fastapi.middleware.cors import CORSMiddleware
from ultralytics import YOLO
import cv2

app = FastAPI()

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

model = YOLO("C:/Users/JAYASHRII/OneDrive/Desktop/CrowdZone/yolov8n.pt")

current_people_count = 0
running = False


@app.get("/start")
def start():
    global running
    running = True
    print("START CALLED")
    return {"status": "started"}

@app.get("/stop")
def stop():
    global running, current_people_count
    print("🛑 STOP RECEIVED")
    running = False
    current_people_count = 0

    # Force close client video connections by returning 200
    return {"status": "stopped"}


def generate_frames():
    global current_people_count, running

    print("📷 Starting video feed...")
    cap = cv2.VideoCapture(0)

    if not cap.isOpened():
        print("Camera failed to open!")
        running = False
        return

    while True:
        if not running:
            print("🔻 Stopping generator loop...")
            break

        ok, frame = cap.read()
        if not ok:
            continue

        results = model(frame)[0]

        # Count people
        people = 0
        for box in results.boxes:
            if int(box.cls[0]) == 0:
                people += 1
                x1, y1, x2, y2 = box.xyxy[0]
                cv2.rectangle(frame, (int(x1), int(y1)), (int(x2), int(y2)),
                              (0, 255, 0), 2)

        current_people_count = people

        _, jpeg = cv2.imencode(".jpg", frame)
        yield (b"--frame\r\n"
               b"Content-Type: image/jpeg\r\n\r\n" +
               jpeg.tobytes() + b"\r\n")

    # VERY IMPORTANT — release camera
    print("🔻 Camera released.")
    cap.release()

    # Send a final empty frame to kill client connection
    yield (
        b"--frame\r\n"
        b"Content-Type: image/jpeg\r\n\r\n" +
        b"" + b"\r\n"
    )

@app.get("/video")
def video_feed():
    print("VIDEO FEED REQUESTED")
    return StreamingResponse(
        generate_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )


@app.get("/count", response_class=PlainTextResponse)
def get_count():
    return str(current_people_count)


