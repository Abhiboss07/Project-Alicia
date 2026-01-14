import speech_recognition as sr
import os
import asyncio
import hashlib
import re
from pathlib import Path

# Try Edge TTS first, fall back to pyttsx3
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False
    import pyttsx3

class AudioModule:
    def __init__(self):
        print("Initializing Audio Module (STT/TTS)...")
        self.recognizer = sr.Recognizer()
        self.mic = sr.Microphone()
        
        # TTS Setup
        if EDGE_TTS_AVAILABLE:
            print("Edge TTS Detected - Using Human-like Voice")
            self.tts_mode = "edge"
            # Natural, human-like voices
            self.voice_english = "en-US-JennyNeural"  # Professional, warm, human-like
            # self.voice_english = "en-US-AriaNeural" # Alternative
            
            self.voice_japanese = "ja-JP-NanamiNeural"  
            self.voice_hindi = "hi-IN-SwaraNeural"  
            
            self.cache_dir = Path("d:/Alicia/LocalAI_Assistant/backend/voice_cache")
            self.cache_dir.mkdir(exist_ok=True)
        else:
            print("Edge TTS Not Found - Using pyttsx3")
            self.tts_mode = "pyttsx3"
            self.engine = pyttsx3.init()
            voices = self.engine.getProperty('voices')
            for voice in voices:
                if 'female' in voice.name.lower() or 'zira' in voice.name.lower():
                    self.engine.setProperty('voice', voice.id)
                    break
            self.engine.setProperty('rate', 180)  # Slightly faster for cuteness
            self.engine.setProperty('volume', 1.0)
        
    def listen(self):
        try:
            with self.mic as source:
                self.recognizer.adjust_for_ambient_noise(source, duration=0.5)
                print("Listening...")
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=10)
            
            print("Recognizing...")
            
            # Try Hindi first, then English
            try:
                text = self.recognizer.recognize_google(audio, language="hi-IN")
                print(f"User said (Hindi): {text}")
                return text
            except:
                # Fallback to English
                try:
                    text = self.recognizer.recognize_google(audio, language="en-IN")
                    print(f"User said (English): {text}")
                    return text
                except:
                    print("Could not understand in either language")
                    return ""
                    
        except sr.WaitTimeoutError:
            return ""
        except Exception as e:
            print(f"Listening error: {e}")
            return ""

    def _get_cache_path(self, text):
        """Generate cache filename from text hash"""
        text_hash = hashlib.md5(text.encode()).hexdigest()
        return self.cache_dir / f"{text_hash}.mp3"
    
    def _detect_language(self, text):
        """Detect language among Hindi, Japanese, and English/Hinglish.
        Returns 'hindi', 'japanese', or 'english'."""
        # Hindi: Devanagari Unicode block
        if any('\u0900' <= char <= '\u097F' for char in text):
            return 'hindi'
        # Japanese: Hiragana, Katakana, CJK Unified Ideographs
        if any('\u3040' <= char <= '\u30FF' or '\u4E00' <= char <= '\u9FFF' for char in text):
            return 'japanese'
        # Default to English/Hinglish (Latin script)
        return 'english'
    
    async def _generate_speech_edge(self, text):
        """Generate speech using Edge TTS and cache it"""
        cache_path = self._get_cache_path(text)
        
        # Use cached if exists
        if cache_path.exists():
            return str(cache_path)
        
        # Detect language and select voice
        lang = self._detect_language(text)
        if lang == 'hindi':
            voice = self.voice_hindi
        elif lang == 'japanese':
            voice = self.voice_japanese
        else:
            voice = self.voice_english
        
        # Generate new
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(str(cache_path))
        return str(cache_path)
    
    def speak(self, text):
        """Speak the given text (blocking)"""
        import re
        
        # Remove emotion tags like [happy], [neutral], [blush], etc.
        clean_text = re.sub(r'\[.*?\]', '', text).strip()
        
        if not clean_text:
            return
        
        print(f"Speaking: {clean_text}")
        
        if self.tts_mode == "edge" and EDGE_TTS_AVAILABLE:
            try:
                # Generate audio using Edge TTS with clean text
                audio_file = asyncio.run(self._generate_speech_edge(clean_text))
                
                # Play with pygame
                import pygame
                pygame.mixer.init()
                pygame.mixer.music.load(audio_file)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.Clock().tick(10)
            except Exception as e:
                print(f"Edge TTS Error: {e}")
        else:
            # pyttsx3 fallback
            try:
                self.engine.say(clean_text)
                self.engine.runAndWait()
            except Exception as e:
                print(f"TTS Error: {e}")

audio_system = AudioModule()
