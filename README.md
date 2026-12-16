# VoicePilot - AI Customer Support Voice Agent

A low-latency, real-time voice customer support agent that listens to natural speech, understands billing and account issues, takes database actions, and replies out loud.

VoicePilot connects three lightweight local audio stages into a seamless spoken loop: **VAD** (Voice Activity Detection) listens for when you start and stop speaking, **STT** (Speech-to-Text) turns your voice into plain text, and **TTS** (Text-to-Speech) converts the agent's reply back into natural spoken audio—so talking to support feels like a real phone call.

---

## Why this project

Most text-based support bots feel slow and robotic, while cloud-only voice APIs add extra latency and cost. VoicePilot runs the full voice pipeline locally inside one clean backend, pairing hands-free speech turn-taking with multi-turn memory and fast database triage.

### This agent handles three core support flows:

1. **Instant account & billing checks:** Looks up a caller's subscription plan, last charge, and billing state in milliseconds to answer routine questions without creating unnecessary tickets.
2. **Smart ticket escalation:** When an issue needs human follow-up (like a duplicate charge or failed renewal), it classifies the category and priority and creates a structured support ticket after confirming with the caller.
3. **Live ticket tracking:** Lets callers check the current status, priority, and summary of any existing ticket by ID.

The result is a fast, distraction-free voice support experience that keeps every answer short, natural, and easy to follow.

---

## Skill Stack

<p align="left">

<img src="https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white" alt="Python" />
<img src="https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white" alt="FastAPI" />
<img src="https://img.shields.io/badge/Chainlit-F80066?logo=chainlit&logoColor=white" alt="Chainlit" />
<img src="https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white" alt="SQLite" />
<img src="https://img.shields.io/badge/SQLAlchemy-D71F00?logo=sqlalchemy&logoColor=white" alt="SQLAlchemy" />
<img src="https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white" alt="Docker" />

</p>

---

## How It Works

### 1. The Concept
VoicePilot acts as a Tier-1 customer support voice agent for **NovaCloud**, a paid SaaS platform with **Free**, **Pro**, and **Team** plans. Instead of making callers repeat their details on hold, the agent checks a lightweight SQLite database (`customers` and `tickets`), answers simple billing questions on the spot, and escalates unresolved problems into clean support tickets.

### 2. Voice Input (`VAD` → `STT`)
When you click the microphone and speak naturally, **Silero VAD** monitors the live audio stream using a short rolling context window to detect speech and wait for a 1-second pause at the end of your sentence. Once you finish talking, **Faster-Whisper** transcribes that audio chunk into text and posts it in the chat window.

### 3. Agent Thinking & Database Tools
The transcribed text goes to an **Agno** agent with multi-turn session memory (`AsyncSqliteDb`). Depending on what you ask, it calls one of three async SQLAlchemy tools:
- **`lookup_customer`:** Checks the caller's plan, billing status, and latest ticket.
- **`create_ticket`:** Logs a prioritized support ticket for billing, account, or bug issues.
- **`get_ticket_status`:** Reads back the live status of a ticket by its ID.

### 4. Voice Output (`TTS`)
The agent keeps every answer to 1–2 short, plain-English sentences. **Kokoro-ONNX** converts that text into a clean `.wav` audio clip and auto-plays it straight in the Chainlit interface.

---

## Video Walkthrough

https://github.com/user-attachments/assets/9c5a63c6-6124-42fb-8f24-535abc62ce3c

*Demo walkthrough recorded with **internal system audio only** on an existing customer account already seeded in the database—showing live Whisper transcription of the caller's turns alongside VoicePilot's real-time spoken responses.*

---

## Project Structure

```text
voicepilot/
├── app/
│   ├── ai/
│   │   └── instance.py          # Agno agent, model client, memory & triage rules
│   ├── core/
│   │   ├── config.py            # Environment settings loader
│   │   └── database.py          # Async SQLAlchemy engine and session setup
│   ├── models/
│   │   ├── chainlit.py          # Chainlit data model definitions
│   │   ├── customer.py          # SQLAlchemy Customer table schema
│   │   └── tickets.py           # SQLAlchemy Ticket table schema
│   ├── services/
│   │   ├── customer_service.py  # Async DB tools (lookup, create, status)
│   │   └── voice_service.py     # Silero VAD, Faster-Whisper STT & Kokoro TTS
│   ├── main.py                  # FastAPI entrypoint and mounted Chainlit UI
│   └── ui.py                    # Interactive Chainlit voice chat interface
└── data/                        # Local SQLite database directory
```

---

## Running the Project

### 1. Clone the repository

```bash
git clone https://github.com/imLeo007/voicepilot.git
cd voicepilot
```

### 2. Configure the environment

Create a `.env` file in the project root:

```env
BASE_URL=https://aicredits.in/v1
PORT=8000
MODELS_DIR=models/
SAMPLE_RATE=16000
FRAMES=512
MODEL=openai/gpt-6-luna
HF_TOKEN=your-hf-token
DATABASE_URL=sqlite+aiosqlite:///data/voicepilot.db
API_KEY=your-api-key
```

### 3. Build and start the service

```bash
docker compose up -d --build
```

This starts the FastAPI and Chainlit server and warms up Silero VAD, Faster-Whisper, and Kokoro-ONNX on startup.

### 4. Start talking

1. Open `http://localhost:8000/chat/` in your browser (or `http://localhost:8000/docs` to test the REST endpoint directly).
2. Click the **microphone icon** and allow browser mic access.
3. Speak naturally about your billing or account issue, pause for 1 second, and listen to VoicePilot respond out loud.

---

## Final Note

VoicePilot is built to make real-time AI voice support simple, fast, and practical. By combining local VAD, STT, and TTS with a focused multi-turn agent and a two-table database, it turns everyday customer support triage into a smooth, hands-free conversation.