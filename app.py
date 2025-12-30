import os
import chainlit as cl
from openai import AsyncOpenAI

# 1. SETUP GROQ
client = AsyncOpenAI(
    api_key=os.environ.get("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)
MODEL_NAME = "llama-3.1-8b-instant"

# 2. LOGIN LOGIC (Admin Added)
@cl.password_auth_callback
def auth(username, password):
    users_db = {
        "ahmedawdah": "1234",
        "admin": "admin"      # <--- Admin Account for the employers
    }
    if username in users_db and users_db[username] == password:
        return cl.User(identifier=username)
    return None

# 3. START CHAT
@cl.on_chat_start
async def start():
    cl.user_session.set("message_history", [{"role": "system", "content": "You are MindOra, a professional business AI assistant."}])
    await cl.Message(content="MindOra Professional is online. Please login.").send()

# 4. AI LOGIC
@cl.on_message
async def main(message: cl.Message):
    message_history = cl.user_session.get("message_history")
    message_history.append({"role": "user", "content": message.content})

    msg = cl.Message(content="")
    await msg.send()

    stream = await client.chat.completions.create(
        messages=message_history, stream=True, model=MODEL_NAME, temperature=0.7, max_tokens=1024
    )

    async for part in stream:
        if token := part.choices[0].delta.content or "":
            await msg.stream_token(token)
    
    message_history.append({"role": "assistant", "content": msg.content})
    await msg.update()
