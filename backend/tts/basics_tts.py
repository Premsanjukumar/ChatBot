import pyttsx3
import threading
import queue
import time
import re

# ===============================
# NORMALIZE GPT TEXT
# ===============================
def normalize(text: str) -> str:
    text = text.encode("ascii", "ignore").decode()   # remove emojis
    text = re.sub(r"[\r\n\t]+", " ", text)           # remove newlines
    text = re.sub(r"\s+", " ", text)                 # collapse spaces
    return text.strip()


# ===============================
# HARD CHUNKER (CRITICAL)
# ===============================
def chunk(text: str, size: int = 90):
    """
    90 chars is SAFE for Windows SAPI.
    This guarantees NO truncation.
    """
    return [text[i:i+size] for i in range(0, len(text), size)]


# ===============================
# QUEUE
# ===============================
tts_queue = queue.Queue()


# ===============================
# WORKER THREAD
# ===============================
def tts_worker():
    while True:
        full_text, gender = tts_queue.get()

        try:
            engine = pyttsx3.init("sapi5")
            engine.setProperty("rate", 165)
            engine.setProperty("volume", 1.0)

            # Voice selection
            for v in engine.getProperty("voices"):
                name = v.name.lower()
                if gender == "male" and "david" in name:
                    engine.setProperty("voice", v.id)
                elif gender == "female" and "zira" in name:
                    engine.setProperty("voice", v.id)

            safe_text = normalize(full_text)
            parts = chunk(safe_text)

            # 🔊 SPEAK EVERY SINGLE PART
            for part in parts:
                engine.say(part)
                engine.runAndWait()
                time.sleep(0.08)   # SAPI stability delay

            engine.stop()
            del engine

        except Exception as e:
            print("[TTS ERROR]", e)

        finally:
            tts_queue.task_done()


threading.Thread(target=tts_worker, daemon=True).start()


# ===============================
# PUBLIC API
# ===============================
def speak(text: str, gender: str = "female"):
    if text and text.strip():
        tts_queue.put((text, gender.lower()))
