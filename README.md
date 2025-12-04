# Groq Voice Assistant with LiveKit

This project demonstrates a real-time voice assistant using [LiveKit](https://livekit.io/), [Groq](https://groq.com/), and Llama 3. It features a Python-based agent that listens to audio, transcribes it using Whisper (via Groq), processes it with Llama 3 (via Groq), and speaks back using PlayAI TTS.

**Repository:** [https://github.com/AditHash/livekit-demo.git](https://github.com/AditHash/livekit-demo.git)

## Features

*   **Real-time Voice Interaction**: Low-latency voice conversations.
*   **Groq Integration**: Uses Groq's fast inference for STT (Whisper) and LLM (Llama 3).
*   **LiveKit Agents Framework**: Built on the robust LiveKit Agents framework.
*   **Web Frontend**: Simple HTML/JS interface to interact with the agent.
*   **Token Server**: FastAPI server to generate access tokens for clients.

## Prerequisites

*   Python 3.12+
*   [LiveKit Cloud](https://cloud.livekit.io/) Project (or self-hosted)
*   [Groq API Key](https://console.groq.com/)
*   [PlayAI API Key](https://play.ht/) (if using PlayAI TTS) or configured TTS provider.

## Installation

This project uses `uv` for dependency management.

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/AditHash/livekit-demo.git
    cd livekit-demo
    ```

2.  **Install dependencies**:
    ```bash
    uv sync
    ```

3.  **Environment Setup**:
    Create a `.env` file in the root directory:
    ```env
    LIVEKIT_URL=<your-livekit-url>
    LIVEKIT_API_KEY=<your-api-key>
    LIVEKIT_API_SECRET=<your-api-secret>
    GROQ_API_KEY=<your-groq-api-key>
    ```

## Running the Project

You need to run the Token Server and the Agent simultaneously, then connect with the Frontend.

### 1. Start the Agent
The agent connects to the LiveKit room and handles the AI logic.
```bash
uv run agent.py dev
```

### 2. Start the Token Server (Backend)
This server provides authentication tokens to the frontend.
```bash
uv run server.py
```

### 3. Run the Frontend
Simply open the `frontend.html` file in your web browser.
*   Click **Start Conversation**.
*   Allow microphone access.
*   Start speaking to the agent!

## Project Structure

*   `agent.py`: Main entry point for the LiveKit Agent. Handles VAD, STT, LLM, and TTS logic.
*   `server.py`: FastAPI backend to generate LiveKit access tokens.
*   `frontend.html`: A simple client-side application to connect to the room and visualize audio.
*   `client.py`: A Python CLI client for testing connection and audio subscription without a browser.
*   `pyproject.toml`: Project dependencies and configuration.
