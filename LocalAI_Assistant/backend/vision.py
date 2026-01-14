import cv2
import mediapipe as mp
import numpy as np

class VisionModule:
    def __init__(self):
        print("Initializing Vision Module (MediaPipe)...")
        self.enabled = False
        try:
            self.mp_face_mesh = mp.solutions.face_mesh
            self.face_mesh = self.mp_face_mesh.FaceMesh(
                max_num_faces=1,
                refine_landmarks=True,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            self.mp_hands = mp.solutions.hands
            self.hands = self.mp_hands.Hands(
                max_num_hands=1,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
            
            self.enabled = True
            print("Vision Module: Active (Face + Hands)")
        except AttributeError:
            print("Vision Module: MediaPipe 'solutions' not found. (Python version incompatibility?) - RUNNING IN VOICE ONLY MODE.")
        except Exception as e:
             print(f"Vision Module: Failed to load. {e}")
        
        self.cap = None

    def start_camera(self):
        if self.enabled and self.cap is None:
            self.cap = cv2.VideoCapture(0)
    
    def stop_camera(self):
        if self.cap:
            self.cap.release()
            self.cap = None

    def get_vision_data(self):
        if not self.enabled:
            return {"found": False, "note": "Vision Disabled"}

        if not self.cap or not self.cap.isOpened():
            self.start_camera()
            if not self.cap.isOpened():
                return None

        success, image = self.cap.read()
        if not success:
            return None

        # Convert to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        image.flags.writeable = False
        
        # Process Face
        face_results = self.face_mesh.process(image)
        # Process Hands
        hand_results = self.hands.process(image)
        
        image.flags.writeable = True

        data = {
            "face_found": False,
            "hand_found": False,
            "gesture": None
        }

        if face_results.multi_face_landmarks:
            face_landmarks = face_results.multi_face_landmarks[0]
            top_lip = face_landmarks.landmark[13]
            bottom_lip = face_landmarks.landmark[14]
            mouth_open = abs(top_lip.y - bottom_lip.y) * 10
            
            data["face_found"] = True
            data["mouth_open"] = mouth_open

        if hand_results.multi_hand_landmarks:
            data["hand_found"] = True
            
            # Robust Wave Detection
            hand = hand_results.multi_hand_landmarks[0]
            wrist = hand.landmark[0]
            
            # Calculate hand height. 
            # 0.0 is top, 1.0 is bottom.
            # Relaxed threshold: Hand just needs to be in upper 60% of screen
            is_hand_high = wrist.y < 0.60
            
            if is_hand_high:
                data["gesture"] = "wave"
                print(f"[Vision] Gesture Candidate: Wave (Wrist Y: {wrist.y:.2f})")
            else:
                 pass
                 # print(f"[Vision] Hand detected but too low (Y: {wrist.y:.2f})")
        
        return data

    # Legacy alias
    def get_face_data(self):
        return self.get_vision_data()

vision_system = VisionModule()
