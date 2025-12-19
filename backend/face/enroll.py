import cv2
import os
import json
import numpy as np

# -----------------------------
# INPUT USER NAME
# -----------------------------
name = input("Enter your name: ").strip()

BASE_DIR = "backend/face/storage"
FACES_BASE = os.path.join(BASE_DIR, "faces")
FACE_DIR = os.path.join(FACES_BASE, name)
LABEL_FILE = os.path.join(BASE_DIR, "labels.json")
MODEL_FILE = os.path.join(BASE_DIR, "trainer.yml")

os.makedirs(FACE_DIR, exist_ok=True)

# -----------------------------
# LOAD / UPDATE LABELS
# -----------------------------
labels = {}
if os.path.exists(LABEL_FILE):
    with open(LABEL_FILE, "r") as f:
        labels = json.load(f)

if name not in labels:
    labels[name] = len(labels)

with open(LABEL_FILE, "w") as f:
    json.dump(labels, f)

label_id = labels[name]

# -----------------------------
# CAPTURE FACE IMAGES
# -----------------------------
cap = cv2.VideoCapture(0)
count = 0

print("Press SPACE to capture | ESC to exit")

while count < 10:
    ret, frame = cap.read()
    if not ret:
        continue

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    cv2.imshow("Enroll Face", gray)

    key = cv2.waitKey(1)
    if key == 32:  # SPACE
        img_path = os.path.join(FACE_DIR, f"{count}.jpg")
        cv2.imwrite(img_path, gray)
        count += 1
        print(f"Captured {count}/10")
    elif key == 27:  # ESC
        break

cap.release()
cv2.destroyAllWindows()

print("[FACE] Image capture complete")

# -----------------------------
# TRAIN LBPH MODEL
# -----------------------------
faces = []
ids = []

for person_name, pid in labels.items():
    person_dir = os.path.join(FACES_BASE, person_name)
    if not os.path.isdir(person_dir):
        continue

    for img_name in os.listdir(person_dir):
        img_path = os.path.join(person_dir, img_name)
        img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue

        img = cv2.resize(img, (200, 200))
        faces.append(img)
        ids.append(pid)

if len(faces) == 0:
    print("[FACE] No training data found. Training aborted.")
    exit(1)

recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.train(faces, np.array(ids))
recognizer.write(MODEL_FILE)

print("[FACE] Training completed successfully")
print(f"[FACE] trainer.yml saved at: {MODEL_FILE}")
print("Enrollment complete")
