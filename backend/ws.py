import json
from flask_sock import Sock
from backend.state import VocalBotState
from backend.face.recognize import recognize_user
from backend.chatbot.gpt_stream import stream_chat
import subprocess
import sys
import os
from backend.stt.whisper_final import record_and_transcribe
from backend.tts.basics_tts import speak
from backend.tts.clone_tts import clone_speak

sock = Sock()

def init_ws(app):
    # 🔴 THIS LINE WAS MISSING
    sock.init_app(app)

    @sock.route("/ws")
    def ws_handler(ws):
        print("[WS] Client connected")

        while True:
            data = ws.receive()
            if data is None:
                print("[WS] Client disconnected")
                break

            print("[WS] Received:", data)
            msg = json.loads(data)
            event = msg.get("event")

            if event == "startup":
                user = recognize_user()
                print("[FACE]", user)

                VocalBotState.user = user
                ws.send(json.dumps({
                    "event": "user_identified",
                    "name": user["name"],
                    "known": user["known"]
                }))

            elif event == "user_text":
                print("[CHAT] User text received:", msg["text"])
                text = msg["text"]
                # Get FULL response in one shot (no streaming confusion)
                # 1️⃣ Get FULL response FIRST
                full_response = "".join(stream_chat(text)).strip()
                print("🔊 FINAL RESPONSE:", full_response)
                ws.send(json.dumps({
                     "event": "bot_text",
                     "text": full_response
                     }))
                VocalBotState.last_response = full_response
                if VocalBotState.voice == "cloned":
                    clone_speak(full_response)
                else:
                    speak(full_response, gender=VocalBotState.voice)



            elif event == "start_bot":
                print("[WS] Start bot requested")
                user = VocalBotState.user  # already recognized at startup
                print("[WS] Sending stored user:", user)
                ws.send(json.dumps({
                    "event": "user_identified",
                    "name": user["name"],
                    "known": user["known"]
                    }))

            elif event == "train_face":
                print("[FACE] Starting face enrollment")
                python_exec = sys.executable  # uses venv python
                enroll_script = os.path.join(
                    os.getcwd(),
                    "backend",
                    "face",
                    "enroll.py"
                )
                subprocess.Popen([python_exec, enroll_script])
                ws.send(json.dumps({
                    "event": "enroll_started"
                    }))
            elif event == "stt_start":
                print("[STT] Voice input requested")
                text = record_and_transcribe()
                print("[STT] Transcribed:", text)
                ws.send(json.dumps({
                    "event": "stt_text",
                    "text": text
                    }))
            elif event == "set_voice":
                VocalBotState.voice = msg.get("voice", "female").lower()
            elif event == "replay_last":
                if VocalBotState.last_response:
                    speak(
                        VocalBotState.last_response,
                        gender=VocalBotState.voice
                        )



