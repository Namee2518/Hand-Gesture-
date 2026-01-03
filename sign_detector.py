"""
Sign Language Detection Module
Uses MediaPipe and computer vision to detect sign language gestures
"""

import cv2
import mediapipe as mp
import numpy as np
from collections import deque
import tensorflow as tf
from sklearn.preprocessing import StandardScaler
import joblib
import os
import json

class SignDetector:
    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.mp_drawing = mp.solutions.drawing_utils
        self.hands = self.mp_hands.Hands(
            static_image_mode=False,
            max_num_hands=2,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.5
        )
        
        # Gesture recognition model
        self.model = None
        self.scaler = None
        self.load_model()
        
        # Gesture buffer for smoothing
        self.gesture_buffer = deque(maxlen=10)
        self.confidence_threshold = 0.7  # balanced threshold for better detection
        self._last_output = None  # debounce last emitted word
        # Wrist position buffers to detect simple motions (for "Bye", "Please", "Sorry")
        self.wrist_x_buffer = deque(maxlen=12)
        self.wrist_y_buffer = deque(maxlen=12)
        # Count consecutive frames with no hands to decay stale detections
        self.no_hand_frames = 0
        
        # Common ASL gestures mapping
        self.gesture_mapping = {
            0: "Hello",
            1: "Thank You",
            2: "Yes",
            3: "No",
            4: "Please",
            5: "Sorry",
            6: "Help",
            7: "Stop",
            8: "Good",
            9: "Bad",
            10: "Love",
            11: "Family",
            12: "Friend",
            13: "School",
            14: "Teacher",
            15: "Student",
            16: "Book",
            17: "Learn",
            18: "Understand",
            19: "Question",
            20: "Answer"
        }
        
    def load_model(self):
        """Load the pre-trained gesture recognition model if present; else use rules."""
        try:
            # Try loading the new model first
            model_path = 'models/hand_sign_model.joblib'
            scaler_path = 'models/hand_sign_model_scaler.joblib'
            labels_path = 'models/hand_sign_model_labels.json'
            
            # If new model doesn't exist, fall back to original model
            if not (os.path.exists(model_path) and os.path.exists(scaler_path) and os.path.exists(labels_path)):
                model_path = 'models/gesture_svm.joblib'
                scaler_path = 'models/landmark_scaler.joblib'
                labels_path = 'models/labels.json'
            if os.path.exists(model_path) and os.path.exists(scaler_path) and os.path.exists(labels_path):
                self.model = joblib.load(model_path)
                self.scaler = joblib.load(scaler_path)
                with open(labels_path, 'r') as f:
                    self.model_labels = json.load(f)
                print('Loaded ML model for gesture recognition')
            else:
                self.model = None
                self.scaler = None
                self.model_labels = None
                print("Using rule-based gesture detection")
        except Exception as e:
            print(f"Error loading model: {e}")
            self.model = None
            self.scaler = None
            self.model_labels = None
            
    def extract_hand_features(self, landmarks):
        """Extract features from hand landmarks"""
        if not landmarks:
            return None
            
        features = []
        for landmark in landmarks.landmark:
            features.extend([landmark.x, landmark.y, landmark.z])
            
        return np.array(features)
        
    def detect_gesture_rule_based(self, landmarks):
        """Rule-based gesture detection using hand landmarks.
        This computes per-finger curl and simple relative tests to map to common words.
        """
        if not landmarks:
            return None

        lm = landmarks.landmark

        # Helper: finger extended if tip is above pip in y (for a vertical upright hand)
        # MediaPipe indices: Thumb(4 tip, 3 ip, 2 mcp), Index(8 tip, 6 pip), Middle(12,10), Ring(16,14), Pinky(20,18)
        def is_extended(tip_idx, pip_idx):
            return (lm[pip_idx].y - lm[tip_idx].y) > 0.07  # threshold to avoid jitter

        # Helper: thumb extended sideways if tip far from wrist in x
        def thumb_extended():
            return abs(lm[4].x - lm[0].x) > 0.08

        index_ext = is_extended(8, 6)
        middle_ext = is_extended(12, 10)
        ring_ext = is_extended(16, 14)
        pinky_ext = is_extended(20, 18)
        thumb_ext = thumb_extended()

        fingers = {
            "Thumb": thumb_ext,
            "Index": index_ext,
            "Middle": middle_ext,
            "Ring": ring_ext,
            "Pinky": pinky_ext,
        }

        # Common patterns mapped to words
        # Utility distances and helpers
        def dist(a, b):
            return np.hypot(lm[a].x - lm[b].x, lm[a].y - lm[b].y)
        wrist_y = lm[0].y
        thumb_tip_y = lm[4].y

        only_thumb = thumb_ext and not any([index_ext, middle_ext, ring_ext, pinky_ext])
        only_index = index_ext and not any([middle_ext, ring_ext, pinky_ext, thumb_ext])
        only_index_middle = index_ext and middle_ext and not ring_ext and not pinky_ext and not thumb_ext
        all_open = index_ext and middle_ext and ring_ext and pinky_ext

        # 1) Like / Dislike / Yes: thumbs orientation
        if only_thumb:
            if thumb_tip_y < wrist_y - 0.02:
                return "Like"
            if thumb_tip_y > wrist_y + 0.02:
                return "Dislike"
            return "Yes"  # fallback if vertical orientation unclear

        # 2) Stop: all fingers extended
        if thumb_ext and all_open:
            return "Stop"

        # 3) Peace: index + middle only
        if only_index_middle:
            return "Peace"

        # 4) Point: only index
        if only_index:
            return "Point"

        # 5) Hello / Hi or Bye: open hand; detect waving with wrist motion
        if all_open and not thumb_ext:
            amp_x = 0.0
            amp_y = 0.0
            if len(self.wrist_x_buffer) >= 6:
                xs = np.array(self.wrist_x_buffer)
                amp_x = xs.max() - xs.min()
            if len(self.wrist_y_buffer) >= 6:
                ys = np.array(self.wrist_y_buffer)
                amp_y = ys.max() - ys.min()
            if amp_x > 0.035 or amp_y > 0.035:
                return "Bye"
            return "Hi"

        # 6) OK sign: index and thumb make a circle (distance between tips small)
        if dist(4, 8) < 0.05 and not ring_ext and not pinky_ext:
            return "OK"

        # 7) Good: thumbs up with index possibly extended (relaxed)
        if thumb_ext and (index_ext or middle_ext) and not (ring_ext or pinky_ext):
            return "Good"

        # 8) Love (ILY): thumb, index, pinky extended; middle & ring down
        if thumb_ext and index_ext and pinky_ext and not middle_ext and not ring_ext:
            return "Love"

        # 9) Call (Shaka): thumb and pinky extended; others down
        if thumb_ext and pinky_ext and not index_ext and not middle_ext and not ring_ext:
            return "Call"

        # 10) Fist: all curled
        if not any([thumb_ext, index_ext, middle_ext, ring_ext, pinky_ext]):
            return "No"  # closed fist as "no" for demo

        # 11) Help: fist + thumb up (approximation)
        if thumb_ext and not index_ext and not middle_ext and not ring_ext and not pinky_ext:
            return "Help"

        # 12) Please: open hand (fingers straight) + subtle wrist circular/vertical movement
        if all_open and not thumb_ext and amp_y > 0.02 and amp_y < 0.06:
            return "Please"

        # 13) Sorry: fist + small circular/vertical motion (approx.)
        if not any([index_ext, middle_ext, ring_ext, pinky_ext]) and amp_y > 0.02 and amp_y < 0.06:
            return "Sorry"

        # 14) Thank you: flat hand (index..pinky straight), thumb touching chin (approx. thumb near index base)
        if all_open and not thumb_ext and dist(4, 5) < 0.05:
            return "Thank you"

        # Default fallbacks from simple finger count mapping
        fingers_up = [name for name, ext in fingers.items() if ext]
        return self.classify_gesture(fingers_up)
        
    def classify_gesture(self, fingers_up):
        """Classify gesture based on finger positions"""
        finger_count = len(fingers_up)
        
        if finger_count == 0:
            return "Closed Fist"
        elif finger_count == 1 and "Index" in fingers_up:
            return "Point"
        elif finger_count == 2 and "Index" in fingers_up and "Middle" in fingers_up:
            return "Peace"
        elif finger_count == 3 and "Index" in fingers_up and "Middle" in fingers_up and "Ring" in fingers_up:
            return "Three"
        elif finger_count == 4:
            return "Four"
        elif finger_count == 5:
            return "Open Hand"
        elif finger_count == 1 and "Thumb" in fingers_up:
            return "Thumbs Up"
        else:
            return "Unknown Gesture"
    
    def detect_gesture_ml(self, landmarks):
        """Predict gesture using trained ML model with normalized landmarks and confidence threshold."""
        if self.model is None or self.scaler is None:
            return None
            
        # Check if hand is clearly visible (not too close to edges)
        lm = landmarks.landmark
        coords = [(p.x, p.y, p.z) for p in lm]
        xs = [c[0] for c in coords]
        ys = [c[1] for c in coords]
        min_x, max_x = min(xs), max(xs)
        min_y, max_y = min(ys), max(ys)
        
        # More lenient edge checking
        EDGE_MARGIN = 0.05
        if min_x < EDGE_MARGIN or max_x > (1 - EDGE_MARGIN) or \
           min_y < EDGE_MARGIN or max_y > (1 - EDGE_MARGIN):
            return None
            
        # More lenient size constraints
        range_x = max(max_x - min_x, 1e-6)
        range_y = max(max_y - min_y, 1e-6)
        if range_x < 0.05 or range_y < 0.05 or range_x > 0.95 or range_y > 0.95:
            return None
            
        scale = max(range_x, range_y)
        cx = (min_x + max_x) / 2.0
        cy = (min_y + max_y) / 2.0
        feats = []
        for x, y, z in coords:
            feats.extend([(x - cx) / scale, (y - cy) / scale, z])
            
        # Convert to numpy array and reshape
        X = np.array(feats, dtype=np.float32).reshape(1, -1)
        
        # Scale features
        Xs = self.scaler.transform(X)
        
        # Get prediction and probability
        pred = self.model.predict(Xs)[0]
        if hasattr(self.model, 'predict_proba'):
            probs = self.model.predict_proba(Xs)[0]
            conf = float(np.max(probs))
            
            # Custom confidence thresholds for different gestures
            required_conf = self.confidence_threshold
            margin_threshold = 0.2  # minimum difference from second highest probability
            
            if conf < required_conf:
                return None
            
            # Ensure clear distinction from other gestures
            sorted_probs = sorted(probs, reverse=True)
            if len(sorted_probs) > 1 and (sorted_probs[0] - sorted_probs[1]) < margin_threshold:
                return None
                    
        return str(pred)
            
    def process_frame(self, frame):
        """Process a single frame for sign detection"""
        # Convert BGR to RGB
        rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Process the frame
        results = self.hands.process(rgb_frame)
        
        detected_gestures = []
        
        if results.multi_hand_landmarks:
            for hand_landmarks in results.multi_hand_landmarks:
                # Draw hand landmarks
                self.mp_drawing.draw_landmarks(
                    frame, hand_landmarks, self.mp_hands.HAND_CONNECTIONS)
                
                # Track wrist x for motion-based gestures
                try:
                    self.wrist_x_buffer.append(hand_landmarks.landmark[0].x)
                    self.wrist_y_buffer.append(hand_landmarks.landmark[0].y)
                except Exception:
                    pass

                # Detect gesture via ML if available, else rule-based
                if self.model is not None and self.scaler is not None:
                    gesture = self.detect_gesture_ml(hand_landmarks)
                    if gesture is None:
                        gesture = self.detect_gesture_rule_based(hand_landmarks)
                else:
                    gesture = self.detect_gesture_rule_based(hand_landmarks)
                if gesture and gesture != "Unknown Gesture":
                    # Add to buffer for smoothing; do not draw raw or emit per hand
                    self.gesture_buffer.append(gesture)
            # reset no-hand counter when at least one hand present
            self.no_hand_frames = 0
        
        else:
            # No hands in frame: increase counter and decay buffers
            self.no_hand_frames += 1
            if self.no_hand_frames >= 3:
                if self.gesture_buffer:
                    self.gesture_buffer.popleft()
                # also slowly shrink wrist buffers
                if self.wrist_x_buffer:
                    self.wrist_x_buffer.popleft()
                if self.wrist_y_buffer:
                    self.wrist_y_buffer.popleft()

        # Get most common gesture from buffer
        if self.gesture_buffer:
            most_common_gesture = max(set(self.gesture_buffer), 
                                    key=self.gesture_buffer.count)
            conf = self.get_gesture_confidence(most_common_gesture)
            if most_common_gesture != "Unknown Gesture" and conf >= self.confidence_threshold:
                # Debounce: only emit if changed
                if most_common_gesture != self._last_output:
                    detected_gestures = [most_common_gesture]
                    self._last_output = most_common_gesture
                else:
                    detected_gestures = [most_common_gesture]
                # Draw final decision with confidence
                cv2.putText(frame, f"{most_common_gesture} ({int(conf*100)}%)", (50, 90), 
                          cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            else:
                detected_gestures = []
        
        return frame, detected_gestures
        
    def get_gesture_confidence(self, gesture):
        """Get confidence score for detected gesture"""
        if not self.gesture_buffer:
            return 0.0
            
        gesture_count = self.gesture_buffer.count(gesture)
        total_gestures = len(self.gesture_buffer)
        return gesture_count / total_gestures if total_gestures > 0 else 0.0

    def set_confidence_threshold(self, threshold: float):
        """Set the minimum confidence required to display a word (0-1)."""
        if threshold < 0.0:
            threshold = 0.0
        if threshold > 1.0:
            threshold = 1.0
        self.confidence_threshold = threshold
