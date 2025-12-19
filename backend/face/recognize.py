import cv2
import os
import json
import numpy as np
from .detect import detect_faces

BASE = "backend/face/storage"
FACES = os.path.join(BASE, "faces")
LABELS = os.path.join(BASE, "labels.json")

def recognize_user():
    # If no labels file → no enrolled users
    if not os.path.exists(LABELS):
        return {"name": "friend", "known": False}

    with open(LABELS) as f:
        labels = json.load(f)

    if not labels:
        return {"name": "friend", "known": False}

    id_to_name = {v: k for k, v in labels.items()}

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    images = []
    ids = []

    # Load training images
    for name, idx in labels.items():
        folder = os.path.join(FACES, name)

        if not os.path.exists(folder):
            continue

        for img in os.listdir(folder):
            path = os.path.join(folder, img)
            gray = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
            if gray is None:
                continue
            images.append(gray)
            ids.append(idx)

    # 🚨 CRITICAL GUARD
    if len(images) == 0:
        return {"name": "friend", "known": False}

    recognizer.train(images, np.array(ids))

    # Capture face
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        return {"name": "friend", "known": False}

    # Warm up camera
    for _ in range(10):
        cap.read()

    ret, frame = cap.read()
    cap.release()

    if not ret:
        return {"name": "friend", "known": False}

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = detect_faces(gray)

    if len(faces) == 0:
        return {"name": "friend", "known": False}

    for (x, y, w, h) in faces:
        face = gray[y:y+h, x:x+w]
        label, confidence = recognizer.predict(face)
        predicted_name = id_to_name[label]
        print("🔍 Predicted:", predicted_name, "Confidence:", confidence)
        known = confidence < 90
        return {
            "name": predicted_name if known else "friend",
            "known": known
            }

    predicted_name = id_to_name[label]
    return {"name": predicted_name if known else "friend", "known": known}


