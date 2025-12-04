import asyncio
import aiohttp
from livekit import rtc

async def main():
    print("--- 🧪 LiveKit Agent Test Client ---")
    
    # 1. Fetch Token from your local FastAPI server
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get('http://localhost:8000/getToken?participant_name=PythonTester') as response:
                data = await response.json()
                token = data.get("token")
                ws_url = data.get("url")
                
                if not token:
                    print("❌ Error: No token received from server.")
                    return
                print(f"✅ Token received for room: {data.get('room')}")
    except Exception as e:
        print(f"❌ Error connecting to token server: {e}")
        print("Make sure 'server.py' is running on port 8000!")
        return

    # 2. Connect to LiveKit Room
    room = rtc.Room()
    
    @room.on("participant_connected")
    def on_participant_connected(participant):
        print(f"👤 Participant joined: {participant.identity}")

    @room.on("track_subscribed")
    def on_track_subscribed(track, publication, participant):
        if track.kind == rtc.TrackKind.KIND_AUDIO:
            print(f"🔊 Audio Track received from: {participant.identity}")
            print("   (This means the Agent is trying to speak to you!)")

    print(f"🔌 Connecting to {ws_url}...")
    try:
        await room.connect(ws_url, token)
        print("✅ Connected to LiveKit!")
    except Exception as e:
        print(f"❌ Failed to connect to LiveKit: {e}")
        return

    # 3. Keep the script running to listen
    print("\n👂 Listening for Agent... (Press Ctrl+C to stop)")
    print("   If the Agent is working, you should see 'Audio Track received' above shortly.")
    
    # Wait forever (or until Ctrl+C)
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        print("\nDisconnecting...")
        await room.disconnect()

if __name__ == "__main__":
    asyncio.run(main())