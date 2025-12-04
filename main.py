import logging
from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    llm,
)
from livekit.plugins import groq, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

# Load environment variables
load_dotenv()

# Configure logging
logger = logging.getLogger("groq-voice-agent")
logger.setLevel(logging.INFO)

def prewarm(proc: JobProcess):
    """
    Preload models to reduce latency.
    """
    try:
        proc.userdata["vad"] = silero.VAD.load()
    except Exception as e:
        logger.error(f"Failed to prewarm VAD: {e}")

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions=(
                "You are a voice assistant created by LiveKit and Groq. "
                "Your interface is entirely voice-based. "
                "Keep your responses concise, conversational, and friendly. "
                "Avoid using markdown, lists, or complex formatting that is hard to speak."
            )
        )

async def entrypoint(ctx: JobContext):
    """
    Main entrypoint for the agent session.
    """
    logger.info(f"Connecting to room {ctx.room.name}")
    
    # Connect to the LiveKit room
    # This automatically subscribes to the user's audio
    await ctx.connect()

    # Wait for a participant (user) to join the room
    participant = await ctx.wait_for_participant()
    logger.info(f"Starting voice assistant for participant {participant.identity}")

    # Initialize the AgentSession
    session = AgentSession(
        vad=ctx.proc.userdata.get("vad") or silero.VAD.load(),
        
        # 1. Speech-to-Text (STT) using Groq
        stt=groq.STT(
            model="whisper-large-v3",
            language="en"
        ),
        
        # 2. Large Language Model (LLM) using Groq
        llm=groq.LLM(
            model="llama-3.3-70b-versatile"
        ),
        
        # 3. Text-to-Speech (TTS) using Groq
        tts=groq.TTS(
            model="playai-tts",
            voice="Arista-PlayAI"
        ),
        
        # 4. Turn Detection
        turn_detection=MultilingualModel(),
    )

    # Start the session with our Assistant logic
    # FIX: Explicitly use keyword arguments for 'room' and 'agent' to avoid order confusion
    await session.start(room=ctx.room, agent=Assistant())

    # Greet the user
    await session.generate_reply(instructions="Say 'Hey there! I'm ready to chat. What's on your mind?'")

if __name__ == "__main__":
    # Run the worker
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        )
    )