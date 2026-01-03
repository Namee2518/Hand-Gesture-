"""
GestureLearnAI - Simple Working Dashboard
A simplified version that works with current Gradio versions
"""

import gradio as gr
import cv2
import numpy as np
import threading
import queue
import time
import os
import json
from PIL import Image

# Import existing modules
from sign_detector import SignDetector
from speech_to_sign import SpeechToSign
from text_to_speech import TextToSpeech

class SimpleDashboard:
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
        """Camera processing loop for sign detection"""
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            print("Error: Could not open camera")
            return
            
        while self.is_camera_running:
            ret, frame = cap.read()
            if not ret:
                continue
                
            # Process frame for sign detection
            try:
                # Flip frame horizontally for mirror effect
                frame = cv2.flip(frame, 1)
                
                # Detect signs
                detection = self.sign_detector.detect_gesture(frame)
                
                # Update current state
                self.current_frame = frame
                if detection:
                    self.current_detection = detection
                    # Convert to speech
                    self.text_to_speech.speak(detection)
                
                # Put frame in queue for display (non-blocking)
                if not self.camera_queue.full():
                    try:
                        self.camera_queue.put_nowait(frame)
                    except queue.Full:
                        pass
                    
            except Exception as e:
                print(f"Camera processing error: {e}")
                
            time.sleep(0.03)  # ~30 FPS
            
        cap.release()
    
    def audio_loop(self):
        """Audio processing loop for speech to sign"""
        self.speech_to_sign.start_listening()
        
        while self.is_listening:
            try:
                text = self.speech_to_sign.get_text_nowait()
                if text:
                    self.current_audio_text = text
                    self.process_speech_to_sign(text)
                    
                time.sleep(0.1)
            except Exception as e:
                print(f"Audio processing error: {e}")
                
        self.speech_to_sign.stop_listening()
    
    def process_speech_to_sign(self, text):
        """Process speech text and create sign queue"""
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
            print(f"Queued {len(sign_queue)} unique signs: {[os.path.basename(p) for p in sign_queue]}")
    
    def get_camera_frame(self):
        """Get latest camera frame for display"""
        if not self.camera_queue.empty():
            try:
                frame = self.camera_queue.get_nowait()
                # Convert BGR to RGB for display
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                return frame_rgb
            except queue.Empty:
                pass
        return None
    
    def get_sign_display(self):
        """Get current sign to display"""
        if self.sign_queue and time.time() - self.last_sign_change > 2.0:
            # Move to next sign
            self.current_sign_idx = (self.current_sign_idx + 1) % len(self.sign_queue)
            self.last_sign_change = time.time()
        
        if self.sign_queue:
            sign_path = self.sign_queue[self.current_sign_idx]
            frame = self.load_frame(sign_path, 0)  # Get first frame
            if frame is not None:
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                return frame_rgb
        
        return None
    
    def start_camera(self):
        """Start camera processing"""
        if not self.is_camera_running:
            self.is_camera_running = True
            self.camera_thread = threading.Thread(target=self.camera_loop)
            self.camera_thread.daemon = True
            self.camera_thread.start()
            return "Camera Started"
        return "Camera Already Running"
    
    def stop_camera(self):
        """Stop camera processing"""
        self.is_camera_running = False
        if self.camera_thread:
            self.camera_thread.join()
        return "Camera Stopped"
    
    def start_listening(self):
        """Start audio listening"""
        if not self.is_listening:
            self.is_listening = True
            self.audio_thread = threading.Thread(target=self.audio_loop)
            self.audio_thread.daemon = True
            self.audio_thread.start()
            return "Listening Started"
        return "Already Listening"
    
    def stop_listening(self):
        """Stop audio listening"""
        self.is_listening = False
        if self.audio_thread:
            self.audio_thread.join()
        return "Listening Stopped"
    
    def get_status(self):
        """Get current system status"""
        status = []
        if self.is_camera_running:
            status.append("Camera: ON")
        else:
            status.append("Camera: OFF")
            
        if self.is_listening:
            status.append("Audio: ON")
        else:
            status.append("Audio: OFF")
            
        if self.current_detection:
            status.append(f"Detected: {self.current_detection}")
            
        if self.current_audio_text:
            status.append(f"Heard: {self.current_audio_text}")
            
        if self.sign_queue:
            status.append(f"Signs: {len(self.sign_queue)} queued")
            
        return "\n".join(status) if status else "System Ready"

# Create dashboard instance
dashboard = SimpleDashboard()

def create_simple_interface():
    """Create a simple Gradio interface"""
    
    with gr.Blocks(title="GestureLearnAI Dashboard") as interface:
        
        gr.Markdown("# GestureLearnAI Dashboard")
        gr.Markdown("Real-time 2-way Sign Language Communication System")
        
        with gr.Row():
            with gr.Column():
                gr.Markdown("### Sign to Voice")
                camera_output = gr.Image(label="Camera Feed", height=300)
                
                with gr.Row():
                    start_camera_btn = gr.Button("Start Camera")
                    stop_camera_btn = gr.Button("Stop Camera")
                
                detection_output = gr.Textbox(label="Detected Sign", interactive=False)
            
            with gr.Column():
                gr.Markdown("### Voice to Sign")
                sign_output = gr.Image(label="Sign Display", height=300)
                
                with gr.Row():
                    start_listening_btn = gr.Button("Start Listening")
                    stop_listening_btn = gr.Button("Stop Listening")
                
                audio_text_output = gr.Textbox(label="Heard Text", interactive=False)
        
        status_output = gr.Textbox(label="System Status", interactive=False, lines=6)
        
        # Event handlers
        start_camera_btn.click(
            fn=dashboard.start_camera,
            outputs=gr.Textbox(visible=False)
        )
        
        stop_camera_btn.click(
            fn=dashboard.stop_camera,
            outputs=gr.Textbox(visible=False)
        )
        
        start_listening_btn.click(
            fn=dashboard.start_listening,
            outputs=gr.Textbox(visible=False)
        )
        
        stop_listening_btn.click(
            fn=dashboard.stop_listening,
            outputs=gr.Textbox(visible=False)
        )
        
        # Update function
        def update_interface():
            camera_frame = dashboard.get_camera_frame()
            sign_frame = dashboard.get_sign_display()
            status = dashboard.get_status()
            
            return (
                camera_frame,
                sign_frame,
                dashboard.current_detection or "No sign detected",
                dashboard.current_audio_text or "No speech detected",
                status
            )
        
        # Set up periodic updates
        interface.load(
            fn=update_interface,
            outputs=[camera_output, sign_output, detection_output, audio_text_output, status_output]
        )
        
        # Add timer for updates (simpler approach)
        timer = gr.Timer(value=0.5)
        timer.tick(
            fn=update_interface,
            outputs=[camera_output, sign_output, detection_output, audio_text_output, status_output]
        )
    
    return interface

if __name__ == "__main__":
    # Create and launch the interface
    interface = create_simple_interface()
    interface.launch(
        server_name="0.0.0.0",
        server_port=7860,
        share=False,  # Disable sharing for now to avoid issues
        show_error=True,
        quiet=False
    )
