import os
from openai import OpenAI
from backend.state import VocalBotState

client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
print("🔑 OPENAI KEY LOADED:", bool(os.getenv("OPENAI_API_KEY")))

def stream_chat(user_text):
    user = VocalBotState.user
    name = user["name"] if user["known"] else "Friend"

    system_prompt = f"""
You are VocalBot, a voice-first intelligent assistant.
You are talking to {name}.
Be friendly and concise.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        *VocalBotState.memory,
        {"role": "user", "content": user_text},
    ]

    # ✅ NON-STREAMING (STABLE)
    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages
    )

    reply = response.choices[0].message.content

    # Save memory
    VocalBotState.memory.append({"role": "user", "content": user_text})
    VocalBotState.memory.append({"role": "assistant", "content": reply})
    VocalBotState.memory = VocalBotState.memory[-6:]

    # Yield once so ws.py still works
    yield reply
