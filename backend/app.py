import sys
from pathlib import Path

# Add PROJECT ROOT to Python path
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))
from flask import Flask
from backend.ws import init_ws
from dotenv import load_dotenv

load_dotenv()
from backend.ws import init_ws
app = Flask(__name__)
init_ws(app)
from backend.face.recognize import recognize_user
from backend.state import VocalBotState

print("🔍 Running face recognition on startup...")
VocalBotState.user = recognize_user()
print("👤 User:", VocalBotState.user)

if __name__ == "__main__":
    print("Backend running on ws://localhost:5000/ws")
    app.run(port=5000)
