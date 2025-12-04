from fastapi import FastAPI

import cv2
import threading
from ultralytics import YOLO
import tkinter as tk
from tkinter import Label

app = FastAPI()


# Load pretrained YOLOv8 model (COCO dataset)
model = YOLO("yolov8n.pt")   # or yolov8s.pt for better accuracy

running = False

def start_detection():
    global running
    running = True
    threading.Thread(target=run_yolo, daemon=True).start()

def stop_detection():
    global running
    running = False

def run_yolo():
    global running

    cap = cv2.VideoCapture(0)

    while running:
        ret, frame = cap.read()
        if not ret:
            continue

        results = model(frame, stream=True)

        people_count = 0

        for r in results:
            for box in r.boxes:
                cls = int(box.cls[0])

                # COCO class 0 = person
                if cls == 0:
                    people_count += 1
                    x1, y1, x2, y2 = box.xyxy[0]
                    cv2.rectangle(frame,
                                  (int(x1), int(y1)),
                                  (int(x2), int(y2)),
                                  (0, 255, 0), 2)

        count_label.config(text=f"People Count: {people_count}")

        cv2.imshow("Live YOLO Detection", frame)
        if cv2.waitKey(1) == 27:  
            break

    cap.release()
    cv2.destroyAllWindows()


# GUI
root = tk.Tk()
root.title("People Detection System")
root.geometry("350x200")

count_label = Label(root, text="People Count: 0", font=("Arial", 16))
count_label.pack(pady=10)

start_button = tk.Button(root, text="START DETECTION", font=("Arial", 14),
                         bg="green", fg="white", command=start_detection)
start_button.pack(pady=10)

stop_button = tk.Button(root, text="STOP DETECTION", font=("Arial", 14),
                        bg="red", fg="white", command=stop_detection)
stop_button.pack(pady=5)

root.mainloop()
