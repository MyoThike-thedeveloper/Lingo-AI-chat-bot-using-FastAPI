from fastapi import FastAPI,HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google import genai
from google.genai import types
import asyncio
import httpx
from dotenv import load_dotenv
import os

load_dotenv()

app= FastAPI()


client = genai.Client(
    api_key=os.getenv("GEMINI_API_KEY"),
    http_options=types.HttpOptions(
        api_version="v1beta",
        async_client_args={"timeout": 60.0},
    ),
)

app.add_middleware(
    CORSMiddleware,
    allow_origins= ["*"],
    allow_methods= ["*"],
    allow_headers= ["*"],
    allow_credentials= True,
)

http_client = httpx.AsyncClient(
    timeout=60.0,
    limits=httpx.Limits(keepalive_expiry=0),
)


BILINGUAL_INSTRUCTION = (
    "You are a helpful AI assistant fluent in English and Burmese (Myanmar Unicode). "
    "Reply in English if the user writes in English. "
    "Reply in polite Burmese Unicode if the user writes in Burmese."
)

class chatRequest(BaseModel):
    message: str

@app.post("/chat")
async def chat(request: chatRequest):
    if not request.message or not request.message.strip():
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    last_error = None
    for attempt in range(3):
        try:
            response = await client.aio.models.generate_content(
                model="gemini-2.5-flash",
                contents=request.message,
                config=types.GenerateContentConfig(
                    system_instruction=BILINGUAL_INSTRUCTION,
                    temperature=0.7,
                ),
            )
            return {"reply": response.text}

        except Exception as e:
            last_error = e
            error_msg = str(e).lower()
            if "disconnected" in error_msg or "connect" in error_msg:
                await asyncio.sleep(1)
                continue
            break

    raise HTTPException(status_code=500, detail=str(last_error))