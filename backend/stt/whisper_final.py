import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import tempfile
import os
from faster_whisper import WhisperModel

model = WhisperModel("base", compute_type="int8")

def record_and_transcribe(duration=6):
    fs = 16000
    print("🎙️ Recording...")

    audio = sd.rec(
        int(duration * fs),
        samplerate=fs,
        channels=1,
        dtype="int16"
    )
    sd.wait()

    with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
        wav.write(f.name, fs, audio)
        path = f.name

    segments, _ = model.transcribe(path)
    text = " ".join(seg.text for seg in segments).strip()

    os.remove(path)
    return text
