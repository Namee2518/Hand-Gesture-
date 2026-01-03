"""
User Interface Module
Creates the GUI for GestureLearnAI
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk
import cv2
import threading

class GestureLearnUI:
    def __init__(self, root, app):
        self.root = root
        self.app = app
        self.camera_label = None
        self.detection_text = None
        self.history_text = None
        
    def create_main_interface(self):
        """Create the main user interface"""
        # Configure grid weights
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        self.root.grid_columnconfigure(1, weight=1)
        
        # Create main frame
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, columnspan=2, sticky="nsew")
        
        # Title
        title_label = ttk.Label(main_frame, text="GestureLearnAI", 
                               font=("Arial", 20, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Left panel - Camera and controls
        left_frame = ttk.LabelFrame(main_frame, text="Camera Feed", padding="10")
        left_frame.grid(row=1, column=0, sticky="nsew", padx=(0, 10))
        
        # Camera display
        self.camera_label = ttk.Label(left_frame, text="Camera not started", 
                                    background="black", foreground="white")
        self.camera_label.grid(row=0, column=0, pady=(0, 10))
        
        # Control buttons
        button_frame = ttk.Frame(left_frame)
        button_frame.grid(row=1, column=0, pady=10)
        
        self.start_button = ttk.Button(button_frame, text="Start Camera", 
                                     command=self.start_camera)
        self.start_button.grid(row=0, column=0, padx=(0, 10))
        
        self.stop_button = ttk.Button(button_frame, text="Stop Camera", 
                                    command=self.stop_camera, state="disabled")
        self.stop_button.grid(row=0, column=1)
        
        # Settings frame
        settings_frame = ttk.LabelFrame(left_frame, text="Settings", padding="10")
        settings_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
        
        # TTS settings
        tts_frame = ttk.Frame(settings_frame)
        tts_frame.grid(row=0, column=0, sticky="ew")
        
        ttk.Label(tts_frame, text="Speech Rate:").grid(row=0, column=0, sticky="w")
        self.rate_var = tk.IntVar(value=150)
        rate_scale = ttk.Scale(tts_frame, from_=100, to=300, 
                             variable=self.rate_var, orient="horizontal")
        rate_scale.grid(row=0, column=1, sticky="ew")
        
        ttk.Label(tts_frame, text="Volume:").grid(row=1, column=0, sticky="w")
        self.volume_var = tk.DoubleVar(value=0.8)
        volume_scale = ttk.Scale(tts_frame, from_=0.0, to=1.0, 
                               variable=self.volume_var, orient="horizontal")
        volume_scale.grid(row=1, column=1, sticky="ew")
        
        # Apply settings button
        ttk.Button(settings_frame, text="Apply Settings", 
                  command=self.apply_settings).grid(row=1, column=0, pady=10)
        
        # Right panel - Detection results
        right_frame = ttk.LabelFrame(main_frame, text="Detection Results", padding="10")
        right_frame.grid(row=1, column=1, sticky="nsew")
        
        # Current detection
        ttk.Label(right_frame, text="Current Detection:", 
                 font=("Arial", 12, "bold")).grid(row=0, column=0, sticky="w")
        
        self.detection_text = tk.Text(right_frame, height=3, width=30, 
                                    font=("Arial", 14, "bold"), 
                                    bg="lightgreen", fg="darkgreen")
        self.detection_text.grid(row=1, column=0, pady=(5, 10), sticky="ew")
        
        # Detection history
        ttk.Label(right_frame, text="Detection History:", 
                 font=("Arial", 12, "bold")).grid(row=2, column=0, sticky="w")
        
        self.history_text = scrolledtext.ScrolledText(right_frame, height=15, width=30)
        self.history_text.grid(row=3, column=0, pady=(5, 0), sticky="nsew")
        
        # Clear history button
        ttk.Button(right_frame, text="Clear History", 
                  command=self.clear_history).grid(row=4, column=0, pady=10)
        
        # Configure grid weights
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        right_frame.grid_rowconfigure(3, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)
        settings_frame.grid_columnconfigure(0, weight=1)
        tts_frame.grid_columnconfigure(1, weight=1)
        
    def start_camera(self):
        """Start the camera"""
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.app.start_camera()
        
    def stop_camera(self):
        """Stop the camera"""
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.app.stop_camera()
        self.camera_label.config(text="Camera stopped", image="")
        
    def update_camera_feed(self, frame):
        """Update the camera feed display"""
        if frame is not None:
            # Resize frame for display
            height, width = frame.shape[:2]
            max_width = 400
            if width > max_width:
                scale = max_width / width
                new_width = int(width * scale)
                new_height = int(height * scale)
                frame = cv2.resize(frame, (new_width, new_height))
            
            # Convert to PIL Image
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update label
            self.camera_label.config(image=photo, text="")
            self.camera_label.image = photo  # Keep a reference
            
    def update_detection_results(self, gestures):
        """Update the detection results display"""
        if gestures:
            gesture_text = " ".join(gestures)
            
            # Update current detection
            self.detection_text.delete(1.0, tk.END)
            self.detection_text.insert(1.0, gesture_text)
            
            # Add to history
            self.history_text.insert(tk.END, f"{gesture_text}\n")
            self.history_text.see(tk.END)
            
    def clear_history(self):
        """Clear the detection history"""
        self.history_text.delete(1.0, tk.END)
        
    def apply_settings(self):
        """Apply TTS settings"""
        rate = self.rate_var.get()
        volume = self.volume_var.get()
        
        self.app.text_to_speech.set_voice_rate(rate)
        self.app.text_to_speech.set_voice_volume(volume)
        
        messagebox.showinfo("Settings Applied", 
                          f"Speech rate: {rate}\nVolume: {volume:.1f}")
        
    def show_error(self, message):
        """Show error message"""
        messagebox.showerror("Error", message)
        
    def show_info(self, message):
        """Show info message"""
        messagebox.showinfo("Info", message)
