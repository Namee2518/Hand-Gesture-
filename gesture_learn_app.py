"""
GestureLearnAI - Main Application
A beautiful UI for sign language detection and speech-to-sign conversion
"""

import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import time
from sign_detector import SignDetector
from speech_to_sign_translator import SpeechToSignTranslator
from text_to_speech import TextToSpeech
import os

class GestureLearnApp:
    def __init__(self):
        # Set theme and color scheme
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Create main window
        self.window = ctk.CTk()
        self.window.title("GestureLearnAI")
        self.window.geometry("1200x800")
        
        # Initialize components
        self.detector = None
        self.speech_to_sign = SpeechToSignTranslator(assets_dir='assets/signs')
        self.tts = TextToSpeech()
        self.camera_active = False
        self.listening_active = False
        
        # TTS cooldown for smooth operation
        self.last_spoken = None
        self.last_spoken_ts = 0.0
        self.tts_cooldown_s = 2.0
        
        # Create UI first
        self.setup_ui()
        
        # Configure text-to-speech
        try:
            self.tts.setup_voice()
            self.update_status("Text-to-speech initialized")
        except Exception as e:
            self.update_status(f"TTS Error: {str(e)}")
            
        # Try to initialize speech recognition
        try:
            import speech_recognition as sr
            self.update_status("Speech recognition available")
        except ImportError:
            self.update_status("Speech recognition not available. Install 'SpeechRecognition' package")
        
        # Create UI components
        self.setup_ui()
        
    def setup_ui(self):
        # Create main container with two columns
        main_container = ctk.CTkFrame(self.window)
        main_container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Left column for camera feed and controls
        left_col = ctk.CTkFrame(main_container)
        left_col.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        
        # Camera view
        self.camera_label = ctk.CTkLabel(left_col, text="")
        self.camera_label.pack(pady=10)
        
        # Control buttons frame
        controls = ctk.CTkFrame(left_col)
        controls.pack(pady=20, fill="x")
        
        # Camera control button
        self.camera_btn = ctk.CTkButton(
            controls, 
            text="Start Camera",
            command=self.toggle_camera,
            width=200,
            height=40,
            font=("Helvetica", 16)
        )
        self.camera_btn.pack(side="left", padx=10)
        
        # Speech control button
        self.speech_btn = ctk.CTkButton(
            controls,
            text="Start Speech Recognition",
            command=self.toggle_speech,
            width=200,
            height=40,
            font=("Helvetica", 16)
        )
        self.speech_btn.pack(side="left", padx=10)
        
        # Right column for output and status
        right_col = ctk.CTkFrame(main_container)
        right_col.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        
        # Detection output
        output_label = ctk.CTkLabel(
            right_col,
            text="Detected Signs",
            font=("Helvetica", 20, "bold")
        )
        output_label.pack(pady=10)
        
        self.output_text = ctk.CTkTextbox(
            right_col,
            width=400,
            height=300,
            font=("Helvetica", 16)
        )
        self.output_text.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Status frame
        status_frame = ctk.CTkFrame(right_col)
        status_frame.pack(fill="x", pady=10, padx=10)
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Status: Ready",
            font=("Helvetica", 14)
        )
        self.status_label.pack(pady=5)
        
    def toggle_camera(self):
        if not self.camera_active:
            # Initialize detector if not already done
            if self.detector is None:
                self.detector = SignDetector()
            
            # Start camera
            self.cap = cv2.VideoCapture(0)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            
            if not self.cap.isOpened():
                self.update_status("Error: Could not open camera")
                return
                
            self.camera_active = True
            self.camera_btn.configure(text="Stop Camera")
            self.update_status("Camera started")
            
            # Start camera thread
            self.camera_thread = threading.Thread(target=self.update_camera)
            self.camera_thread.daemon = True
            self.camera_thread.start()
        else:
            # Stop camera
            self.camera_active = False
            self.camera_btn.configure(text="Start Camera")
            self.update_status("Camera stopped")
            if hasattr(self, 'cap'):
                self.cap.release()
    
    def toggle_speech(self):
        if not self.listening_active:
            # Initialize speech recognition if not already done
            if self.speech_to_sign is None:
                self.speech_to_sign = SpeechToSign()
            
            # Start listening
            self.speech_to_sign.start_listening()
            self.listening_active = True
            self.speech_btn.configure(text="Stop Speech Recognition")
            self.update_status("Speech recognition started")
            
            # Start speech processing thread
            self.speech_thread = threading.Thread(target=self.process_speech)
            self.speech_thread.daemon = True
            self.speech_thread.start()
        else:
            # Stop listening
            if self.speech_to_sign:
                self.speech_to_sign.stop_listening()
            self.listening_active = False
            self.speech_btn.configure(text="Start Speech Recognition")
            self.update_status("Speech recognition stopped")
    
    def update_camera(self):
        last_detection = None
        last_detection_time = 0
        tts_cooldown = 2.0  # speak at most once every 2 seconds
        
        while self.camera_active:
            ret, frame = self.cap.read()
            if not ret:
                continue
                
            # Flip frame for mirror effect
            frame = cv2.flip(frame, 1)
            
            # Process frame for gesture detection
            processed_frame, gestures = self.detector.process_frame(frame)
            
            # Update detection output if new gesture detected
            if gestures:
                current_time = time.time()
                word = " ".join(gestures)
                
                # Only update and speak if it's a new gesture or enough time has passed
                if word != last_detection or (current_time - last_detection_time) > tts_cooldown:
                    self.update_output(f"Detected: {word}\n")
                    # Speak the detected word
                    self.tts.speak(word)
                    last_detection = word
                    last_detection_time = current_time
            
            # Convert frame to PhotoImage for display
            frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = ImageTk.PhotoImage(image=img)
            
            # Update camera feed
            self.camera_label.configure(image=img)
            self.camera_label.image = img
    
    def process_speech(self):
        while self.listening_active:
            if not self.speech_to_sign:
                break
                
            # Get the next text from speech recognition
            text = self.speech_to_sign.get_text_nowait()
            if text:
                self.update_output(f"Speech Input: {text}\n")
                # Speak the text back as confirmation
                self.tts.speak(f"You said: {text}")
                
            # Check for any errors
            status = self.speech_to_sign.get_status()
            if status.get('last_error'):
                self.update_status(f"Speech Error: {status['last_error']}")
            
            # Small delay to prevent CPU overload
            time.sleep(0.1)
    
    def update_output(self, text):
        self.output_text.insert("end", text)
        self.output_text.see("end")
    
    def update_status(self, status):
        self.status_label.configure(text=f"Status: {status}")
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = GestureLearnApp()
    app.run()