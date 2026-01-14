import mediapipe as mp
print(f"MediaPipe Version: {mp.__version__}")
try:
    print(f"Solutions available: {hasattr(mp, 'solutions')}")
    if hasattr(mp, 'solutions'):
        print("face_mesh:", hasattr(mp.solutions, 'face_mesh'))
except Exception as e:
    print(f"Error accessing solutions: {e}")
