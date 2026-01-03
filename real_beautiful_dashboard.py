"""
GestureLearnAI - Real Beautiful Dashboard
Works with actual camera and microphone data
"""

from flask import Flask, render_template, request, jsonify, Response
from flask_cors import CORS
import cv2
import numpy as np
import threading
import queue
import time
import os
import json
from PIL import Image
import base64
import io

# Import existing modules
from sign_detector import SignDetector
from speech_to_sign import SpeechToSign
from text_to_speech import TextToSpeech

app = Flask(__name__)
CORS(app)

class RealBeautifulDashboard:
    def __init__(self):
        # Initialize components
        self.sign_detector = SignDetector()
        self.speech_to_sign = SpeechToSign()
        self.text_to_speech = TextToSpeech()
        
        # State management
        self.is_camera_running = False
        self.is_listening = False
        self.camera_thread = None
        self.audio_thread = None
        
        # Queues for communication
        self.camera_queue = queue.Queue(maxsize=5)
        self.audio_queue = queue.Queue(maxsize=5)
        
        # Load sign mapping
        self.sign_mapping = self.load_sign_mapping()
        
        # Current state
        self.current_frame = None
        self.current_detection = None
        self.current_audio_text = ""
        self.sign_queue = []
        self.current_sign_idx = 0
        self.last_sign_change = 0
        
        # System status
        self.system_status = {
            'camera': 'OFF',
            'microphone': 'OFF',
            'speaker': 'READY',
            'performance': 'OPTIMAL'
        }
        
    def load_sign_mapping(self):
        """Load sign mapping from assets"""
        mapping_path = "assets/signs/mapping.json"
        if os.path.exists(mapping_path):
            try:
                with open(mapping_path, 'r') as f:
                    return json.load(f)
            except Exception as e:
                print(f"Error loading mapping: {e}")
        return {}
    
    def load_frame(self, path, frame_idx=0):
        """Load frame from image, gif, or video"""
        ext = os.path.splitext(path)[1].lower()
        if ext in ['.gif']:
            try:
                im = Image.open(path)
                im.seek(frame_idx % im.n_frames)
                bgr = cv2.cvtColor(np.array(im.convert('RGB')), cv2.COLOR_RGB2BGR)
                return bgr
            except Exception:
                return None
        elif ext in ['.mp4', '.avi', '.mov', '.mkv']:
            try:
                cap = cv2.VideoCapture(path)
                total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
                if total_frames > 0:
                    cap.set(cv2.CAP_PROP_POS_FRAMES, frame_idx % total_frames)
                    ret, frame = cap.read()
                    cap.release()
                    if ret:
                        return frame
                cap.release()
                return None
            except Exception:
                return None
        else:
            return cv2.imread(path, cv2.IMREAD_COLOR)
    
    def camera_loop(self):
        """REAL camera processing loop for sign detection"""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open camera")
            self.system_status['camera'] = 'ERROR'
            return
            
        self.system_status['camera'] = 'ON'
        print("🎥 REAL Camera started - processing actual video feed")
        
        while self.is_camera_running:
            ret, frame = cap.read()
            if not ret:
                continue
                
            # Process frame for REAL sign detection
            try:
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # REAL sign detection using your existing detector
                detection = self.sign_detector.detect_gesture(frame)
                
                # Update current state
                self.current_frame = frame
                if detection and detection != self.current_detection:
                    self.current_detection = detection
                    print(f"🎯 REAL Detection: {detection}")
                    # Convert to speech
                    self.text_to_speech.speak(detection)
                
                # Encode frame for web display
                ret, buffer = cv2.imencode('.jpg', frame)
                if ret:
                    frame_base64 = base64.b64encode(buffer).decode('utf-8')
                    if not self.camera_queue.full():
                        try:
                            self.camera_queue.put_nowait(frame_base64)
                        except queue.Full:
                            pass
                    
            except Exception as e:
                print(f"Camera processing error: {e}")
                
            time.sleep(0.03)  # ~30 FPS
            
        cap.release()
        self.system_status['camera'] = 'OFF'
        print("🎥 Camera stopped")
    
    def audio_loop(self):
        """REAL audio processing loop for speech to sign"""
        self.speech_to_sign.start_listening()
        self.system_status['microphone'] = 'ON'
        print("🎤 REAL Microphone started - listening for actual speech")
        
        while self.is_listening:
            try:
                # REAL speech recognition using your existing system
                text = self.speech_to_sign.get_text_nowait()
                if text and text != self.current_audio_text:
                    self.current_audio_text = text
                    print(f"🗣️ REAL Speech heard: {text}")
                    self.process_speech_to_sign(text)
                    
                time.sleep(0.1)
            except Exception as e:
                print(f"Audio processing error: {e}")
                
        self.speech_to_sign.stop_listening()
        self.system_status['microphone'] = 'OFF'
        print("🎤 Microphone stopped")
    
    def process_speech_to_sign(self, text):
        """Process REAL speech text and create sign queue"""
        t = text.lower().strip()
        # Enhanced phrase normalization
        t = t.replace('.', '').replace(',', '').replace('!', '').replace('?', '').replace(';', '')
        t = t.replace('"', '').replace("'", '').replace('(', '').replace(')', '')
        t = ' '.join(t.split())
        
        words = t.split()
        sign_queue = []
        seen_words = set()
        
        # Process words and phrases
        i = 0
        while i < len(words):
            phrase_found = False
            for phrase_len in range(min(3, len(words) - i), 0, -1):
                phrase = ' '.join(words[i:i + phrase_len])
                if phrase in self.sign_mapping and phrase not in seen_words:
                    fname = self.sign_mapping[phrase]
                    path = os.path.join("assets/signs", fname)
                    if os.path.exists(path):
                        sign_queue.append(path)
                        seen_words.add(phrase)
                        i += phrase_len
                        phrase_found = True
                        break
            
            if not phrase_found:
                word = words[i]
                if word in self.sign_mapping and word not in seen_words:
                    fname = self.sign_mapping[word]
                    path = os.path.join("assets/signs", fname)
                    if os.path.exists(path):
                        sign_queue.append(path)
                        seen_words.add(word)
                i += 1
        
        if sign_queue:
            self.sign_queue = sign_queue
            self.current_sign_idx = 0
            self.last_sign_change = time.time()
            print(f"📝 REAL Sign queue created: {len(sign_queue)} signs")
            for i, sign_path in enumerate(sign_queue):
                print(f"   {i+1}. {os.path.basename(sign_path)}")
    
    def get_current_sign_frame(self):
        """Get current REAL sign frame for display"""
        if self.sign_queue and time.time() - self.last_sign_change > 2.0:
            # Move to next sign
            self.current_sign_idx = (self.current_sign_idx + 1) % len(self.sign_queue)
            self.last_sign_change = time.time()
            if self.sign_queue:
                current_sign = os.path.basename(self.sign_queue[self.current_sign_idx])
                print(f"🎬 Showing sign: {current_sign}")
        
        if self.sign_queue:
            sign_path = self.sign_queue[self.current_sign_idx]
            frame = self.load_frame(sign_path, 0)  # Get first frame
            if frame is not None:
                ret, buffer = cv2.imencode('.jpg', frame)
                if ret:
                    return base64.b64encode(buffer).decode('utf-8')
        
        return None

# Create dashboard instance
dashboard = RealBeautifulDashboard()

# Flask routes
@app.route('/')
def index():
    """Serve the beautiful dashboard"""
    return render_template('real_beautiful_dashboard.html')

@app.route('/api/start_camera', methods=['POST'])
def start_camera():
    """Start REAL camera processing"""
    if not dashboard.is_camera_running:
        dashboard.is_camera_running = True
        dashboard.camera_thread = threading.Thread(target=dashboard.camera_loop)
        dashboard.camera_thread.daemon = True
        dashboard.camera_thread.start()
        print("🚀 REAL Camera started via API")
        return jsonify({'status': 'success', 'message': 'REAL Camera started'})
    return jsonify({'status': 'error', 'message': 'Camera already running'})

@app.route('/api/stop_camera', methods=['POST'])
def stop_camera():
    """Stop REAL camera processing"""
    dashboard.is_camera_running = False
    if dashboard.camera_thread:
        dashboard.camera_thread.join()
    print("🛑 REAL Camera stopped via API")
    return jsonify({'status': 'success', 'message': 'REAL Camera stopped'})

@app.route('/api/start_listening', methods=['POST'])
def start_listening():
    """Start REAL audio listening"""
    if not dashboard.is_listening:
        dashboard.is_listening = True
        dashboard.audio_thread = threading.Thread(target=dashboard.audio_loop)
        dashboard.audio_thread.daemon = True
        dashboard.audio_thread.start()
        print("🚀 REAL Microphone started via API")
        return jsonify({'status': 'success', 'message': 'REAL Listening started'})
    return jsonify({'status': 'error', 'message': 'Already listening'})

@app.route('/api/stop_listening', methods=['POST'])
def stop_listening():
    """Stop REAL audio listening"""
    dashboard.is_listening = False
    if dashboard.audio_thread:
        dashboard.audio_thread.join()
    print("🛑 REAL Microphone stopped via API")
    return jsonify({'status': 'success', 'message': 'REAL Listening stopped'})

@app.route('/api/status')
def get_status():
    """Get current system status"""
    return jsonify({
        'camera': dashboard.system_status['camera'],
        'microphone': dashboard.system_status['microphone'],
        'speaker': dashboard.system_status['speaker'],
        'performance': dashboard.system_status['performance'],
        'detected_sign': dashboard.current_detection or 'No sign detected',
        'heard_text': dashboard.current_audio_text or 'No speech detected',
        'sign_queue_length': len(dashboard.sign_queue),
        'current_sign_index': dashboard.current_sign_idx
    })

@app.route('/api/camera_feed')
def camera_feed():
    """Get latest REAL camera frame"""
    if not dashboard.camera_queue.empty():
        try:
            frame_base64 = dashboard.camera_queue.get_nowait()
            return jsonify({'frame': frame_base64})
        except queue.Empty:
            pass
    return jsonify({'frame': None})

@app.route('/api/sign_display')
def sign_display():
    """Get current REAL sign frame"""
    sign_frame = dashboard.get_current_sign_frame()
    if sign_frame:
        return jsonify({'frame': sign_frame})
    return jsonify({'frame': None})

if __name__ == '__main__':
    # Create templates directory if it doesn't exist
    os.makedirs('templates', exist_ok=True)
    
    # Copy the HTML file to templates directory
    import shutil
    if os.path.exists('beautiful_dashboard.html'):
        shutil.copy('beautiful_dashboard.html', 'templates/real_beautiful_dashboard.html')
    else:
        print("beautiful_dashboard.html not found!")
        exit(1)
    
    print("Starting GestureLearnAI REAL Beautiful Dashboard...")
    print("Open your browser and go to: http://localhost:5000")
    print("This dashboard uses REAL camera and microphone data!")
    print("No more simulated data - actual sign detection and speech recognition!")
    
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)
