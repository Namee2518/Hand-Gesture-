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
        
        # Activity flags
        self.camera_active = False
        self.listening_active = False
        
        # TTS cooldown for smooth operation
        self.last_spoken = None
        self.last_spoken_ts = 0.0
        self.tts_cooldown_s = 2.0
        
        # Create UI components
        self.setup_ui()
        
    def setup_ui(self):
        # Create main container
        container = ctk.CTkFrame(self.window)
        container.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Create header with title
        header = ctk.CTkFrame(container)
        header.pack(fill="x", pady=(0, 20))
        
        title = ctk.CTkLabel(
            header,
            text="GestureLearnAI",
            font=("Helvetica", 24, "bold")
        )
        title.pack(pady=10)
        
        # Create two columns
        columns = ctk.CTkFrame(container)
        columns.pack(fill="both", expand=True)
        
        # Left column (Camera/Sign View)
        left_col = ctk.CTkFrame(columns)
        left_col.pack(side="left", fill="both", expand=True, padx=(0, 10))
        
        # Display area for camera/signs
        self.display_label = ctk.CTkLabel(left_col, text="")
        self.display_label.pack(pady=10, expand=True)
        
        # Control buttons
        controls = ctk.CTkFrame(left_col)
        controls.pack(fill="x", pady=20)
        
        # Camera button
        self.camera_btn = ctk.CTkButton(
            controls,
            text="Start Sign Detection",
            command=self.toggle_camera,
            width=200,
            height=40,
            font=("Helvetica", 16),
            fg_color="#2B7A0B",
            hover_color="#1E5607"
        )
        self.camera_btn.pack(side="left", padx=10, expand=True)
        
        # Speech button
        self.speech_btn = ctk.CTkButton(
            controls,
            text="Start Speech to Sign",
            command=self.toggle_speech,
            width=200,
            height=40,
            font=("Helvetica", 16),
            fg_color="#0B5394",
            hover_color="#073763"
        )
        self.speech_btn.pack(side="left", padx=10, expand=True)
        
        # Right column (Output and Status)
        right_col = ctk.CTkFrame(columns)
        right_col.pack(side="right", fill="both", expand=True, padx=(10, 0))
        
        # Output area
        output_label = ctk.CTkLabel(
            right_col,
            text="Detection Log",
            font=("Helvetica", 20, "bold")
        )
        output_label.pack(pady=10)
        
        self.output_text = ctk.CTkTextbox(
            right_col,
            width=400,
            height=400,
            font=("Helvetica", 14)
        )
        self.output_text.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Status area
        status_frame = ctk.CTkFrame(right_col)
        status_frame.pack(fill="x", pady=10)
        
        self.status_label = ctk.CTkLabel(
            status_frame,
            text="Ready to start...",
            font=("Helvetica", 14)
        )
        self.status_label.pack(pady=10)
        
    def toggle_camera(self):
        if not self.camera_active:
            # Stop speech mode if active
            if self.listening_active:
                self.toggle_speech()
            
            # Initialize detector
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
            self.camera_btn.configure(
                text="Stop Sign Detection",
                fg_color="#CC0000",
                hover_color="#990000"
            )
            self.update_status("Sign detection started")
            
            # Start camera thread
            self.camera_thread = threading.Thread(target=self.process_camera)
            self.camera_thread.daemon = True
            self.camera_thread.start()
        else:
            # Stop camera
            self.camera_active = False
            self.camera_btn.configure(
                text="Start Sign Detection",
                fg_color="#2B7A0B",
                hover_color="#1E5607"
            )
            self.update_status("Sign detection stopped")
            if hasattr(self, 'cap'):
                self.cap.release()
    
    def toggle_speech(self):
        if not self.listening_active:
            # Stop camera if active
            if self.camera_active:
                self.toggle_camera()
            
            # Start speech recognition
            self.speech_to_sign.start()
            self.listening_active = True
            self.speech_btn.configure(
                text="Stop Speech to Sign",
                fg_color="#CC0000",
                hover_color="#990000"
            )
            self.update_status("Speech to sign started")
            
            # Start speech thread
            self.speech_thread = threading.Thread(target=self.process_speech)
            self.speech_thread.daemon = True
            self.speech_thread.start()
        else:
            # Stop speech recognition
            self.speech_to_sign.stop()
            self.listening_active = False
            self.speech_btn.configure(
                text="Start Speech to Sign",
                fg_color="#0B5394",
                hover_color="#073763"
            )
            self.update_status("Speech to sign stopped")
    
    def process_camera(self):
        last_detection = None
        last_detection_time = 0
        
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
                if word != last_detection or (current_time - last_detection_time) > 1.0:
                    self.update_output(f"Sign: {word}\n")
                    
                    # Text-to-speech with cooldown
                    if (current_time - self.last_spoken_ts) >= self.tts_cooldown_s and word != self.last_spoken:
                        self.tts.speak_now(word)
                        self.last_spoken = word
                        self.last_spoken_ts = current_time
                        
                    last_detection = word
                    last_detection_time = current_time
            
            # Convert frame to PhotoImage for display
            frame_rgb = cv2.cvtColor(processed_frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = ImageTk.PhotoImage(image=img)
            
            # Update display
            self.display_label.configure(image=img)
            self.display_label.image = img
    
    def process_speech(self):
        while self.listening_active:
            # Update speech-to-sign translator
            self.speech_to_sign.update()
            
            # Get display information
            info = self.speech_to_sign.get_display_info()
            
            # Update text output if there's new text
            if info['text']:
                self.update_output(f"Speech: {info['text']}\n")
                
                # Text-to-speech with cooldown
                now = time.time()
                if (now - self.last_spoken_ts) >= self.tts_cooldown_s and info['text'] != self.last_spoken:
                    self.tts.speak_now(info['text'])
                    self.last_spoken = info['text']
                    self.last_spoken_ts = now
            
            # Update display
            frame = self.speech_to_sign.create_display_frame()
            if frame is not None:
                img = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
                img = ImageTk.PhotoImage(image=img)
                self.display_label.configure(image=img)
                self.display_label.image = img
            
            # Update status
            if info['status']:
                self.update_status(info['status'])
            
            time.sleep(0.1)  # Prevent high CPU usage
    
    def update_output(self, text):
        self.output_text.insert("end", text)
        self.output_text.see("end")
        
    def update_status(self, status):
        self.status_label.configure(text=status)
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    app = GestureLearnApp()
    app.run()