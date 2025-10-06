import cv2, requests, time

SERVER = "http://localhost:5000"

cap = cv2.VideoCapture("./sample.mp4")
while True:
    ret, frame = cap.read()
    if not ret:
        break
    ret, buf = cv2.imencode(".jpg", frame)
    if not ret:
        continue
    requests.post(f"{SERVER}/upload_frame/cam1", data=buf.tobytes(), timeout=0.2)
    requests.post(f"{SERVER}/upload_frame/cam2", data=buf.tobytes(), timeout=0.2)
    time.sleep(0.05)
