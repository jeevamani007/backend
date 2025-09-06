from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
import os
import traceback
import google.generativeai as genai
from dotenv import load_dotenv
import asyncio

# Load environment variables
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or "AIzaSyCic8d5-4Iwa04e9_DLRWae4dxtDNFnPkI"
if not GEMINI_API_KEY:
    raise RuntimeError("Missing GEMINI_API_KEY in .env file")

# Configure Gemini API
genai.configure(api_key=GEMINI_API_KEY)

# FastAPI app
app = FastAPI()

# Allow CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Serve static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    history: list = []

class ChatResponse(BaseModel):
    response: str
    history: list

# Conversation history storage
conversation_history = {}

# Routes
@app.get("/")
async def root():
    return FileResponse("static/index.html")

@app.get("/health")
async def health():
    return JSONResponse({"status": "ok", "gemini_key_set": bool(GEMINI_API_KEY)})

@app.post("/chat", response_model=ChatResponse)
async def chat(chat_data: ChatMessage):
    try:
        user_message = chat_data.message
        session_id = "default"

        if session_id not in conversation_history:
            conversation_history[session_id] = []

        # Append user message
        conversation_history[session_id].append(f"You: {user_message}")
        prompt = "\n".join(conversation_history[session_id]) + "\nAssistant:"

        # Optional small delay to simulate typing
        await asyncio.sleep(0.3)

        # Generate response from Gemini
        model = genai.GenerativeModel("gemini-1.5-flash")
        response = model.generate_content(prompt)
        reply = response.text

        # Append assistant response
        conversation_history[session_id].append(f"Assistant: {reply}")

        return ChatResponse(response=reply, history=conversation_history[session_id])

    except Exception as e:
        print("Chat Error:\n", traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Gemini error: {str(e)}")

@app.delete("/chat/clear")
async def clear_chat():
    global conversation_history
    conversation_history = {}
    return {"message": "Chat history cleared"}
