import asyncio

from contextlib import asynccontextmanager

from chainlit.utils import mount_chainlit

from fastapi import FastAPI, File, HTTPException, Response, UploadFile

from app.ai.instance import agent

from app.services.voice_service import (
    load_stt,
    load_tts,
    load_vad,
    synthesize_speech,
    transcribe_audio,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    load_vad()
    
    load_stt()
    
    load_tts()

    yield


app = FastAPI(title="VoicePilot", version="1.0.0", lifespan=lifespan)


@app.get("/")
async def root() -> dict:
    return {"message": "VoicePilot is running."}


@app.post("/voice-test")
async def voice_test(audio: UploadFile = File(...)) -> Response:
    audio_bytes = await audio.read()
    
    if not audio_bytes:
        raise HTTPException(status_code=400, detail="Uploaded audio file is empty.")

    transcript = await asyncio.to_thread(transcribe_audio, audio_bytes)
    
    if not transcript:
        raise HTTPException(status_code=422, detail="No clear speech detected in audio.")

    reply = await agent.arun(transcript)
    
    wav_bytes = await asyncio.to_thread(synthesize_speech, (reply.content or "").strip())
    
    return Response(content=wav_bytes, media_type="audio/wav")


mount_chainlit(app=app, target="app/ui.py", path="/chat")
