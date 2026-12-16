from functools import lru_cache

import io

import os

import threading

import urllib.request

import wave

from faster_whisper import WhisperModel

from faster_whisper.vad import get_vad_model

from kokoro_onnx import Kokoro

import numpy as np

from app.core.config import settings

KOKORO_BASE_URL = (
    "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0"
)

SAMPLE_RATE = settings.sample_rate

_stt_lock = threading.Lock()

_tts_lock = threading.Lock()


def _kokoro_file(filename: str) -> str:
    path = os.path.join(settings.models_dir, filename)
    
    if not os.path.isfile(path):
    
        os.makedirs(settings.models_dir, exist_ok=True)
    
        urllib.request.urlretrieve(f"{KOKORO_BASE_URL}/{filename}", path)
    
    return path


@lru_cache(maxsize=1)
def load_vad():
    return get_vad_model()


@lru_cache(maxsize=1)
def load_stt() -> WhisperModel:
    return WhisperModel("small.en", device="cpu", compute_type="int8")


@lru_cache(maxsize=1)
def load_tts() -> Kokoro:
    return Kokoro(
        _kokoro_file("kokoro-v1.0.int8.onnx"),
        _kokoro_file("voices-v1.0.bin"),
    )


class VADGatekeeper:
    """Buffers incoming 16 kHz speech frames and emits one audio array after silence."""

    STEP_FRAMES = 5
    
    STEP_SAMPLES = 512 * STEP_FRAMES      # 2,560 samples (160 ms)
    
    CONTEXT_SAMPLES = 512 * 16            # 8,192 samples (512 ms)

    def __init__(self, threshold: float = 0.35, silence_seconds: float = 1.0) -> None:
        self.vad = load_vad()
    
        self.threshold = threshold
    
        self.max_silence_steps = max(1, int((silence_seconds * SAMPLE_RATE) / self.STEP_SAMPLES))
    
        self.reset()

    def reset(self) -> None:
        self._pending = np.empty(0, dtype=np.float32)
    
        self._context = np.zeros(self.CONTEXT_SAMPLES, dtype=np.float32)
    
        self._speech_frames: list[np.ndarray] = []
    
        self._speaking = False
    
        self._silence_steps = 0

    def push_audio(self, chunk_16k: np.ndarray) -> np.ndarray | None:
        self._pending = np.concatenate([self._pending, chunk_16k])

        while self._pending.shape[0] >= self.STEP_SAMPLES:
            step = self._pending[:self.STEP_SAMPLES]
    
            self._pending = self._pending[self.STEP_SAMPLES:]

            self._context = np.concatenate([self._context[self.STEP_SAMPLES:], step])
    
            probs = np.asarray(self.vad(self._context)).reshape(-1)
    
            prob = float(np.max(probs[-self.STEP_FRAMES:]))

            if prob >= self.threshold:
                self._speaking = True
    
                self._silence_steps = 0
    
                self._speech_frames.append(step)
    
            elif self._speaking:
                self._speech_frames.append(step)
    
                self._silence_steps += 1
    
                if self._silence_steps >= self.max_silence_steps:
                    return self.flush()

        return None

    def flush(self) -> np.ndarray | None:
        utterance = np.concatenate(self._speech_frames) if self._speech_frames else None
    
        self.reset()
    
        return utterance


def transcribe_audio(audio: np.ndarray | bytes) -> str:
    if isinstance(audio, bytes):
        if not audio:
            return ""
    
        source = io.BytesIO(audio)
    
    elif audio.size == 0:
        return ""
    
    else:
        source = audio

    with _stt_lock:
        segments, _ = load_stt().transcribe(source, beam_size=1, language="en")
        
        return " ".join(seg.text.strip() for seg in segments).strip()


def synthesize_speech(text: str, voice: str = "af_heart", speed: float = 1.0) -> bytes:
    clean = text.strip()
    
    if not clean:
        return b""

    with _tts_lock:
        samples, sample_rate = load_tts().create(clean, voice=voice, speed=speed, lang="en-us")

    pcm16 = (np.clip(samples, -1.0, 1.0) * 32767.0).astype(np.int16)
    
    buf = io.BytesIO()
    
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
    
        wav.setsampwidth(2)
    
        wav.setframerate(sample_rate)
    
        wav.writeframes(pcm16.tobytes())
    
    return buf.getvalue()
