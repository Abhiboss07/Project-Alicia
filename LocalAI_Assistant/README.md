# Local 3D AI Assistant - Alicia

**A cute, offline-first anime assistant that lives in your computer.**
> Features: Voice Chat, Face Tracking, Emotional Resonance, "Visual Novel" Style UI.

## 1. Prerequisites
- **Python 3.10+**
- **Node.js 18+**
- **Webcam & Microphone**

## 2. Quick Setup
1. **Download a VRM Model**:
   - Get a cute model (e.g., from VRoid Hub).
   - **Rename it to:** `model.vrm`
   - **Move it to:** `d:\Alicia\LocalAI_Assistant\frontend\public\model.vrm`

2. **Run Installer**:
   - Double-click `setup_all.bat`.

3. **Start Alicia**:
   - Double-click `run_app.bat`.

## 3. How to Interact
- **Speak**: Say "Hello", "I love you", "You are cute".
- **Watch**: 
  - **Eyes**: She looks at you and blinks naturally.
  - **Mouth**: She lip-syncs when talking.
  - **Emotions**: She will `[blush]`, get `[sad]`, or be `[happy]` based on what you say.

## 4. Emotional System
Alicia uses a tag system to express feelings.
- `[happy]` -> Smiles.
- `[sad]` -> Frowns/Looks down.
- `[blush]` -> Cheeks get flushed (if supported) or shy smile.
- `[angry]` -> Furrows brows.

## Troubleshooting
- **No Sound?**: Ensure volume is up; she uses system TTS.
- **VRM Not Loading?**: Check `frontend/public/model.vrm` exists.
- **Face Tracking Stuck?**: Ensure room is lit; the webcam needs to see your face.
