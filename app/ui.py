import asyncio

import chainlit as cl

import numpy as np

from app.ai.instance import agent

from app.services.voice_service import (
    SAMPLE_RATE,
    VADGatekeeper,
    synthesize_speech,
    transcribe_audio,
)


CHAINLIT_INPUT_RATE = 24000


def pcm24k_to_16k_float32(pcm_bytes: bytes) -> np.ndarray:
    if not pcm_bytes:
        return np.empty(0, dtype=np.float32)
    
    audio_24k = np.frombuffer(pcm_bytes, dtype=np.int16).astype(np.float32) / 32768.0
    
    target_len = int(audio_24k.size * SAMPLE_RATE / CHAINLIT_INPUT_RATE)
    
    return np.interp(
        np.linspace(0, audio_24k.size, target_len, endpoint=False),
        np.arange(audio_24k.size),
        audio_24k,
    ).astype(np.float32)


async def _respond_with_voice(user_text: str) -> None:
    async with cl.user_session.get("turn_lock"):
        reply = await agent.arun(user_text, session_id=cl.user_session.get("id"))
    
        reply_text = (reply.content or "").strip()
    
        if not reply_text:
            return

        wav_bytes = await asyncio.to_thread(synthesize_speech, reply_text)
    
        elements = (
            [cl.Audio(name="reply.wav", content=wav_bytes, mime="audio/wav", auto_play=True, display="inline")]
            if wav_bytes
            else []
        )
    
        await cl.Message(content=reply_text, elements=elements).send()


async def _handle_utterance(utterance: np.ndarray | None) -> None:
    if utterance is None:
        return
    
    if transcript := await asyncio.to_thread(transcribe_audio, utterance):
    
        await cl.Message(content=transcript, author="You", type="user_message").send()
    
        await _respond_with_voice(transcript)


@cl.data_layer
def get_data_layer():
    return None


@cl.on_chat_start
async def on_chat_start() -> None:
    cl.user_session.set("vad", VADGatekeeper())
    
    cl.user_session.set("turn_lock", asyncio.Lock())

    content = (
        "### 👋 Hi, I'm **VoicePilot** - Your AI Customer Support Voice Agent\n\n"
        "Click the **microphone** below and speak naturally I'll listen, transcribe, check your account, and reply out loud.\n\n"
        "**What I can help you with:**\n"
        "- **Account & Billing Checks:** Verify your plan, payment status, and recent charges.\n"
        "- **Smart Ticket Escalation:** Create prioritized support tickets for billing, account, or bug issues.\n"
        "- **Ticket Tracking:** Look up live updates by ticket ID.\n\n"
        "**Try saying:**\n"
        "> *\"Hi, I'm {name} and I think I got charged twice for my Pro plan.\"*\n"
        "> *\"Can you check the status of ticket number 1?\"*"
    )

    await cl.Message(content=content).send()


@cl.on_audio_start
async def on_audio_start() -> bool:
    return True


@cl.on_audio_chunk
async def on_audio_chunk(chunk: cl.InputAudioChunk) -> None:
    vad: VADGatekeeper = cl.user_session.get("vad")
    
    await _handle_utterance(vad.push_audio(pcm24k_to_16k_float32(chunk.data)))


@cl.on_audio_end
async def on_audio_end() -> None:
    vad: VADGatekeeper = cl.user_session.get("vad")
    
    await _handle_utterance(vad.flush())


@cl.on_message
async def on_message(message: cl.Message) -> None:
    if text := message.content.strip():
        await _respond_with_voice(text)
