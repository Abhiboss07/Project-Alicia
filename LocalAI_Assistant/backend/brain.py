import json
import os
from datetime import datetime
from pathlib import Path
import re

# Try LangChain/Ollama first
try:
    from langchain_community.llms import Ollama
    from langchain.prompts import ChatPromptTemplate
    from langchain.schema.output_parser import StrOutputParser
    import httpx
    try:
        httpx.get("http://localhost:11434", timeout=1.0)
        USE_LLM = True
    except:
        USE_LLM = False
        print("Ollama NOT detected. Using keyword responses.")
except ImportError:
    USE_LLM = False

class BrainModule:
    def __init__(self):
        print("Initializing AI Brain...")
        
        self.memory_dir = Path("d:/Alicia/LocalAI_Assistant/backend/memory")
        self.memory_dir.mkdir(exist_ok=True)
        self.conversation_history = []
        self.user_profile = self._load_user_profile()
        
        self.last_interaction_time = datetime.now()
        self.autonomous_prompts = [
            "[happy] Hey! What are you working on?",
            "[neutral] You've been quiet... everything okay?",
            "[happy] Want to take a break? Chat with me!",
            "[blush] I miss talking to you...",
            "[neutral] How's your day going so far?",
        ]
        
        if USE_LLM:
            self.llm = Ollama(model="llama2", base_url="http://localhost:11434")
            self.use_llm = True
            self.personality = """You are Alicia, a cute anime girl AI assistant living on the user's desktop.

Personality: Sweet, caring, playful
Languages: Speak naturally in English, Hindi, or Hinglish (mix) - match the user's language
Abilities: Move around desktop, perform animations

Movement Commands:
- "move left/right/center/top/bottom"
- Corner positions: "top left", "bottom right", etc.

Animation Commands:
- walk, dance, sit, stand (idle)

Always include emotion tags: [happy], [sad], [blush], [neutral]
Keep responses short (1-2 sentences)
Respond in the same language the user speaks to you
"""
        else:
            self.use_llm = False
            print("Using fallback conversation system")
            
        self.last_gesture_time = 0
    
    def _load_user_profile(self):
        profile_path = self.memory_dir / "user_profile.json"
        if profile_path.exists():
            with open(profile_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"name": "Abhi", "mood_history": [], "preferences": {}}
    
    def _save_user_profile(self):
        profile_path = self.memory_dir / "user_profile.json"
        with open(profile_path, 'w', encoding='utf-8') as f:
            json.dump(self.user_profile, f, indent=2, ensure_ascii=False)
    
    def _save_conversation(self, user_input, ai_response):
        timestamp = datetime.now().isoformat()
        self.conversation_history.append({
            "timestamp": timestamp,
            "user": user_input,
            "ai": ai_response
        })
        
        log_file = self.memory_dir / f"conversation_{datetime.now().strftime('%Y-%m-%d')}.json"
        with open(log_file, 'a', encoding='utf-8') as f:
            json.dump({"timestamp": timestamp, "user": user_input, "ai": ai_response}, f, ensure_ascii=False)
            f.write('\n')
    
    def _detect_animation_command(self, user_input):
        """Detect animation commands in user input"""
        text = user_input.lower()
        
        if any(x in text for x in ["walk", "walking", "pace"]):
            return "walk"
        elif any(x in text for x in ["dance", "dancing", "groove"]):
            return "dance"
        elif any(x in text for x in ["sit", "sitting", "sit down", "rest"]):
            return "sit"
        elif any(x in text for x in ["idle", "stop", "relax", "stand"]):
            return "idle"
        elif any(x in text for x in ["wave", "hello", "hi"]): 
            # If user says hello, we can wave back
            return "wave_back"
        
        return None
    
    def _detect_movement_command(self, user_input):
        """Detect movement commands in user input"""
        text = user_input.lower()
        
        # Movement patterns
        if any(x in text for x in ["come here", "come to me", "center", "come back"]):
            return "center"
        elif "left" in text:
            if "top" in text or "up" in text: return "top-left"
            elif "bottom" in text or "down" in text: return "bottom-left"
            return "left"
        elif "right" in text:
            if "top" in text or "up" in text: return "top-right"
            elif "bottom" in text or "down" in text: return "bottom-right"
            return "right"
        elif "top" in text or "up" in text:
            if "left" in text: return "top-left"
            elif "right" in text: return "top-right"
            return "top"
        elif "bottom" in text or "down" in text:
            if "left" in text: return "bottom-left"
            elif "right" in text: return "bottom-right"
            return "bottom"
        
        return None
    
    def process_visuals(self, vision_data):
        """Process visual data (gestures) and return reaction if needed"""
        if not vision_data or not vision_data.get("gesture"):
            return None
            
        gesture = vision_data.get("gesture")
        current_time = datetime.now().timestamp()
        
        # Cooldown check (5 seconds) to prevent spamming
        if current_time - self.last_gesture_time < 5.0:
            if gesture == "wave":
                print("[Brain] Ignored Wave (Cooldown)")
            return None
            
        if gesture == "wave":
            self.last_gesture_time = current_time
            print("[Brain] Processing Wave Gesture!")
            
            responses = [
                "[happy] Hi! I see you waving at me! 👋",
                "[happy] Hello there! giving you a wave back!",
                "[happy] Hey! Look at us waving at each other!",
                "[happy] Hi! Nice to see you too!"
            ]
            import random
            return {
                "response": random.choice(responses),
                "animation_command": "wave_back"
            }
            
        return None

    def think(self, user_input, user_emotion=None):
        self.last_interaction_time = datetime.now()
        
        # Detect movement and animation commands
        movement_command = self._detect_movement_command(user_input)
        animation_command = self._detect_animation_command(user_input)
        
        if user_emotion:
            self.user_profile.setdefault("mood_history", []).append({
                "timestamp": datetime.now().isoformat(),
                "emotion": user_emotion
            })
            self._save_user_profile()
        
        # Generate response
        response = ""
        
        if movement_command:
            responses = {
                "center": "[happy] Okay, coming to the center!",
                "left": "[happy] Moving to the left.",
                "right": "[happy] Heading right.",
                "top": "[happy] Going up!",
                "bottom": "[happy] Dropping down.",
                "top-left": "[happy] Top left it is!",
                "top-right": "[happy] Top right, on my way.",
                "bottom-left": "[happy] Bottom left corner.",
                "bottom-right": "[happy] Heading to bottom right."
            }
            response = responses.get(movement_command, "[happy] Moving now!")
            
        elif self.use_llm:
            try:
                context = "\n".join([f"User: {h['user']}\nAlicia: {h['ai']}" 
                                    for h in self.conversation_history[-3:]])
                
                prompt_text = self.personality
                if user_emotion:
                    prompt_text += f"\n\nUser's current emotion: {user_emotion}"
                if context:
                    prompt_text += f"\n\nRecent conversation:\n{context}"
                
                prompt = ChatPromptTemplate.from_messages([
                    ("system", prompt_text),
                    ("user", "{input}")
                ])
                chain = prompt | self.llm | StrOutputParser()
                response = chain.invoke({"input": user_input}).strip()
            except Exception as e:
                response = "[confused] Sorry, I got a bit lost there."
        else:
             # Natural conversational fallback (Human-like)
            text = user_input.lower()
            import random
            
            # --- Robust Response Pools (Polished) ---
            
            greetings = [
                "[happy] Hey! How's it going?",
                "[happy] Hi there! What's on your mind?",
                "[happy] Hello! I'm here and ready to hang out.",
                "[happy] Hey! It's great to see you."
            ]
            
            compliments = [
                "[blush] Aww, that's so nice of you to say!",
                "[blush] You're making me blush! Thank you!",
                "[happy] That makes me so happy, thanks!",
                "[blush] You're pretty awesome yourself, you know?"
            ]
            
            status_checks = [
                "[happy] I'm doing really well! Just enjoying being on your screen.",
                "[happy] I'm feeling great! Thanks for checking in.",
                "[neutral] Everything is running smoothly here.",
                "[happy] I'm fantastic! Ready for whatever you need."
            ]
            
            farewells = [
                "[sad] Aww, leaving so soon? Bye!",
                "[neutral] See you later! Don't be a stranger.",
                "[happy] Bye! Have a great time!",
                "[happy] Catch you later!"
            ]
            
            identity = [
                "[happy] I'm Alicia! I'm your virtual desktop companion.",
                "[happy] My name is Alicia. I live here on your desktop!",
                "[neutral] I'm an AI assistant, but I like to think we're friends."
            ]
            
            unknown_responses = [
                "[neutral] I'm not sure I quite caught that.",
                "[happy] That sounds interesting! Tell me more.",
                "[neutral] classic.",
                "[happy] I'm listening!",
                "[neutral] Could you say that again?",
                "[happy] nice!"
            ]

            # --- Logic ---

            if any(x in text for x in ["hello", "hi ", "hey", "sup", "howdy", "greetings"]):
                response = random.choice(greetings)
            elif any(x in text for x in ["bye", "goodbye", "see ya", "later"]):
                response = random.choice(farewells)
            elif any(x in text for x in ["nice", "cool", "cute", "beautiful", "smart", "good job", "amazing", "love"]):
                response = random.choice(compliments)
            elif any(x in text for x in ["how are you", "what's up", "how doing", "status"]):
                response = random.choice(status_checks)
            elif any(x in text for x in ["who are you", "your name", "introduce"]):
                response = random.choice(identity)
            else:
                response = random.choice(unknown_responses)
        
        # Handle animation commands override
        if animation_command:
            anim_responses = {
                "walk": "[happy] Stretching my legs!",
                "dance": "[happy] Time to dance!",
                "sit": "[happy] Taking a seat.",
                "idle": "[neutral] Standing by.",
                "wave_back": "[happy] Hi!! *waves*"
            }
            if not movement_command:
                response = anim_responses.get(animation_command, response)
        
        self._save_conversation(user_input, response)
        return {
            "response": response, 
            "movement_command": movement_command,
            "animation_command": animation_command
        }

brain_system = BrainModule()
