"""
GestureLearnAI Demo Script
Simple demonstration of the sign language detection system
"""

import cv2
import mediapipe as mp
import time
from sign_detector import SignDetector
from text_to_speech import TextToSpeech

def simple_demo():
    """Simple demo without GUI"""
    print("GestureLearnAI Demo - Simple Sign Detection")
    print("Press 'q' to quit")
    
    # Use shared SignDetector with rule-based word mapping
    detector = SignDetector()
    tts = TextToSpeech()
    last_spoken = None
    last_spoken_ts = 0.0
    latest_word = None
    last_seen_ts = 0.0
    tts_cooldown_s = 2.0  # speak at most once every 2 seconds
    
    # Debug: Print loaded model information
    if detector.model is not None:
        print("\nModel Information:")
        print(f"Available labels: {detector.model_labels}")
        print(f"Model type: {type(detector.model).__name__}")
        print("Model is loaded and ready")
    
    # Initialize camera
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    
    if not cap.isOpened():
        print("Error: Could not open camera")
        return
    
    print("Camera opened successfully!")
    print("Show your hand to the camera and make gestures")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("Error: Could not read frame")
            break
            
        # Flip frame horizontally for mirror effect
        frame = cv2.flip(frame, 1)
        
        # Use detector to process frame and obtain word-level gestures
        frame, gestures = detector.process_frame(frame)
        if gestures:
            # sign_detector already draws final label; just print once here
            word = " ".join(gestures)
            print(f"Detected: {word}")
            now = time.time()
            latest_word = word
            last_seen_ts = now
        else:
            # No gestures: stop speaking and do not schedule speech
            tts.stop_speaking()
            latest_word = None

        # TTS policy: speak only the most recent word, on a 2s cooldown, and only if it's current
        now = time.time()
        if latest_word and (now - last_spoken_ts) >= tts_cooldown_s and latest_word != last_spoken:
            # Ensure the word is still current (seen within last 0.6s)
            if (now - last_seen_ts) <= 0.6:
                tts.speak_now(latest_word)
                last_spoken = latest_word
                last_spoken_ts = now
        
        # Display the frame
        cv2.imshow('GestureLearnAI Demo', frame)
        
        # Check for quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("Demo ended")

def detect_simple_gesture(landmarks):
    """Deprecated: kept for reference; not used after integrating SignDetector."""
    return None

if __name__ == "__main__":
    simple_demo()
