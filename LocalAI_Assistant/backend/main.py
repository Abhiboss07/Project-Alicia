import uvicorn
from fastapi import FastAPI, WebSocket
from fastapi.middleware.cors import CORSMiddleware
import asyncio
import time
import threading
from datetime import datetime, timedelta

from vision import vision_system
from audio import audio_system
from brain import brain_system

app = FastAPI()

# CORS for browser access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global state
state = {
    "is_listening": False,
    "is_speaking": False,
    "last_ai_response": "", 
    "last_user_input": "",
    "user_emotion": None
}

# Conversation Loop (Background Thread)
def conversation_loop():
    print("Starting Conversation Loop...")
    vision_system.start_camera()
    
    last_autonomous_check = datetime.now()
    
    while True:
        try:
            # Check for autonomous conversation (every 5 minutes)
            if (datetime.now() - last_autonomous_check).seconds > 300:
                if not state["is_speaking"] and not state["is_listening"]:
                    autonomous_prompt = brain_system.generate_autonomous_prompt()
                    if autonomous_prompt:
                        print(f"[Autonomous] Alicia: {autonomous_prompt}")
                        state["last_ai_response"] = autonomous_prompt
                        state["is_speaking"] = True
                        audio_system.speak(autonomous_prompt)
                        state["is_speaking"] = False
                last_autonomous_check = datetime.now()
            
            # Regular conversation loop
            if not state["is_speaking"]:
                # 1. Listen
                state["is_listening"] = True
                user_text = audio_system.listen()
                state["is_listening"] = False
                
                if user_text.strip():
                    state["last_user_input"] = user_text
                    print(f"Heard: {user_text}")
                    
                    # 2. Think (returns dict with response and movement_command)
                    result = brain_system.think(user_text, state.get("user_emotion"))
                    response = result["response"]
                    state["last_ai_response"] = response
                    state["movement_command"] = result.get("movement_command")
                    state["animation_command"] = result.get("animation_command")
                    print(f"Replying: {response}")
                    
                    # 3. Speak
                    state["is_speaking"] = True
                    audio_system.speak(response)
                    state["is_speaking"] = False
                    state["movement_command"] = None
                    state["animation_command"] = None
                    
                    time.sleep(0.5)
        
        except Exception as e:
            print(f"Conversation loop error: {e}")
        
        time.sleep(0.1)

# Start conversation in background
threading.Thread(target=conversation_loop, daemon=True).start()

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("WebSocket client connected!")
    
    try:
        while True:
            # Get current vision data (Face + Hands)
            vision_data = vision_system.get_vision_data()
            
            # Detect emotion from face (if vision is enabled)
            if vision_data and vision_data.get("face_found"):
                # Simple emotion detection placeholder
                pass
            
            # Check for visual gestures (e.g. Wave)
            if not state["is_speaking"]:
                reaction = brain_system.process_visuals(vision_data)
                if reaction:
                    print(f"[Visual Reaction] {reaction['response']}")
                    state["last_ai_response"] = reaction["response"]
                    state["animation_command"] = reaction.get("animation_command")
                    state["movement_command"] = reaction.get("movement_command")
                    
                    # Speak response in background thread to avoid blocking WebSocket
                    def speak_reaction(text):
                        try:
                            state["is_speaking"] = True
                            audio_system.speak(text)
                        except Exception as e:
                            print(f"Speak Error: {e}")
                        finally:
                            state["is_speaking"] = False
                            # Reset commands after speaking
                            state["animation_command"] = None
                    
                    threading.Thread(target=speak_reaction, args=(reaction["response"],)).start()

            # Server → Client: Real-time update
            payload = {
                "type": "update",
                "face": vision_data, # Send full vision data including hands
                "state": state
            }
            await websocket.send_json(payload)
            
            # Handle potential client messages (future: manual text input)
            try:
                client_msg = await asyncio.wait_for(websocket.receive_text(), timeout=0.01)
                # Process if needed
            except asyncio.TimeoutError:
                pass
            
            await asyncio.sleep(0.033)  # ~30fps
            
    except Exception as e:
        print(f"WebSocket error: {e}")
    finally:
        print("WebSocket disconnected")

if __name__ == "__main__":
    print("=" * 50)
    print("🌸 Alicia - Local AI Assistant 🌸")
    print("=" * 50)
    print("Vision System: Ready (MediaPipe installed)")
    print("=" * 50)
    uvicorn.run(app, host="127.0.0.1", port=8000)
