import threading
from pathlib import Path

import sounddevice as sd
from TTS.api import TTS

# ===============================
# PATHS
# ===============================
BASE_DIR = Path(__file__).parent
VOICE_DIR = BASE_DIR / "voices" / "default"
REFERENCE_WAV = VOICE_DIR / "reference.wav"

# ===============================
# LOAD XTTS (CPU)
# ===============================
print("[XTTS] Loading XTTS v2 (CPU)...")

tts = TTS(
    model_name="tts_models/multilingual/multi-dataset/xtts_v2",
    progress_bar=False,
    gpu=False
)

print("[XTTS] XTTS loaded successfully")

# ===============================
# INTERNAL WORKER
# ===============================
def _xtts_worker(text: str):
    try:
        wav = tts.tts(
            text=text,
            speaker_wav=str(REFERENCE_WAV),
            language="en"
        )

        # 🔊 PLAY AUDIO CORRECTLY
        sd.play(wav, samplerate=22050)
        sd.wait()

    except Exception as e:
        print("[XTTS ERROR]", e)

# ===============================
# PUBLIC API
# ===============================
def clone_speak(text: str):
    if not text or not text.strip():
        return

    threading.Thread(
        target=_xtts_worker,
        args=(text,),
        daemon=True
    ).start()
