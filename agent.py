import logging
from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    WorkerOptions,
    cli,
    llm,
    AutoSubscribe,
)
from livekit.plugins import groq, silero
from livekit.plugins.turn_detector.multilingual import MultilingualModel

load_dotenv()

# Configure logging
logger = logging.getLogger("groq-voice-agent")
logger.setLevel(logging.INFO)

def prewarm(proc: JobProcess):
    try:
        proc.userdata["vad"] = silero.VAD.load()
    except Exception as e:
        logger.error(f"Failed to prewarm VAD: {e}")

class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="You are a helpful voice assistant. Keep answers short."
        )

async def entrypoint(ctx: JobContext):
    logger.info(f"Connecting to room {ctx.room.name}")
    
    # 1. Connect and explicitly subscribe to Audio
    await ctx.connect(auto_subscribe=AutoSubscribe.AUDIO_ONLY)

    # 2. Add a listener to confirm audio connection
    @ctx.room.on("track_subscribed")
    def on_track_subscribed(track: rtc.Track, publication: rtc.TrackPublication, participant: rtc.RemoteParticipant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            logger.info(f"✅ AUDIO TRACK SUBSCRIBED from {participant.identity}!")

    participant = await ctx.wait_for_participant()
    logger.info(f"Participant joined: {participant.identity}")

    # 3. Initialize Session
    session = AgentSession(
        vad=ctx.proc.userdata.get("vad") or silero.VAD.load(),
        stt=groq.STT(model="whisper-large-v3", language="en"),
        llm=groq.LLM(model="llama-3.3-70b-versatile"),
        tts=groq.TTS(model="playai-tts", voice="Arista-PlayAI"),
        # We use VAD-only first to ensure it works. 
        # You can uncomment turn_detection later if this works.
        # turn_detection=MultilingualModel(), 
    )

    # 4. Debug Speech Detection
    @session.on("user_started_speaking")
    def on_user_started_speaking():
        logger.info("🎤 User started speaking...")

    @session.on("user_stopped_speaking")
    def on_user_stopped_speaking():
        logger.info("End of speech detected. Thinking...")

    # 5. Start the session
    # Pass room and agent as keyword arguments
    await session.start(room=ctx.room, agent=Assistant())

    await session.generate_reply(instructions="Say 'Hey! I am listening.'")

if __name__ == "__main__":
    cli.run_app(
        WorkerOptions(
            entrypoint_fnc=entrypoint,
            prewarm_fnc=prewarm,
        )
    )