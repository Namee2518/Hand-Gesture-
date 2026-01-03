"""
GestureLearnAI - Main Application
Vision-Based Sign & Gesture Tutoring System
"""

import cv2
import tkinter as tk
from tkinter import ttk, scrolledtext
import threading
import queue
from sign_detector import SignDetector
from text_to_speech import TextToSpeech
from ui_interface import GestureLearnUI

class GestureLearnApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("GestureLearnAI - Sign Language Translator")
        self.root.geometry("1200x800")
        
        # Initialize components
        self.sign_detector = SignDetector()
        self.text_to_speech = TextToSpeech()
        self.ui = GestureLearnUI(self.root, self)
        
        # Threading for real-time processing
        self.camera_thread = None
        self.is_running = False
        self.result_queue = queue.Queue()
        
        # Start the application
        self.setup_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    def setup_ui(self):
        """Setup the user interface"""
        self.ui.create_main_interface()
        
    def start_camera(self):
        """Start the camera and sign detection"""
        if not self.is_running:
            self.is_running = True
            self.camera_thread = threading.Thread(target=self.camera_loop)
            self.camera_thread.daemon = True
            self.camera_thread.start()
            
    def stop_camera(self):
        """Stop the camera and sign detection"""
        self.is_running = False
        if self.camera_thread:
            self.camera_thread.join()
            
    def camera_loop(self):
        """Main camera processing loop"""
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        
        while self.is_running:
            ret, frame = cap.read()
            if not ret:
                break
                
            # Process frame for sign detection
            processed_frame, detected_signs = self.sign_detector.process_frame(frame)
            
            # Update UI with results
            if detected_signs:
                self.result_queue.put(detected_signs)
                
            # Display camera feed
            self.ui.update_camera_feed(processed_frame)
            
            # Check for results in queue
            try:
                while True:
                    signs = self.result_queue.get_nowait()
                    self.ui.update_detection_results(signs)
                    # Convert to speech
                    if signs:
                        text = " ".join(signs)
                        self.text_to_speech.speak(text)
            except queue.Empty:
                pass
                
        cap.release()
        
    def on_closing(self):
        """Handle application closing"""
        self.stop_camera()
        self.root.destroy()
        
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = GestureLearnApp()
    app.run() 