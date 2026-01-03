"""
Text-to-Speech Module
Converts detected sign language gestures to spoken text
"""

import pyttsx3
import threading
import queue

class TextToSpeech:
    def __init__(self):
        self.engine = pyttsx3.init()
        self.setup_voice()
        self.speech_queue = queue.Queue()
        self.is_speaking = False
        
    def setup_voice(self):
        """Setup the text-to-speech engine"""
        # Get available voices
        voices = self.engine.getProperty('voices')
        
        # Try to set a female voice (usually index 1)
        if len(voices) > 1:
            self.engine.setProperty('voice', voices[1].id)
        
        # Set speech rate and volume
        self.engine.setProperty('rate', 150)  # Speed of speech
        self.engine.setProperty('volume', 0.8)  # Volume level (0.0 to 1.0)
        
    def speak(self, text):
        """Convert text to speech"""
        if not text or text.strip() == "":
            return
            
        # Add to speech queue
        # Coalesce duplicate consecutive entries
        try:
            last = self.speech_queue.queue[-1]
            if last == text:
                return
        except Exception:
            pass
        self.speech_queue.put(text)
        
        # Start speech thread if not already running
        if not self.is_speaking:
            speech_thread = threading.Thread(target=self._speech_worker)
            speech_thread.daemon = True
            speech_thread.start()
            
    def _speech_worker(self):
        """Worker thread for speech processing"""
        self.is_speaking = True
        
        while not self.speech_queue.empty():
            try:
                text = self.speech_queue.get_nowait()
                self.engine.say(text)
                self.engine.runAndWait()
            except queue.Empty:
                break
                
        self.is_speaking = False
        
    def stop_speaking(self):
        """Stop current speech"""
        self.engine.stop()
        self.is_speaking = False
        # Drain any queued stale items
        self.clear_queue()
        
    def set_voice_rate(self, rate):
        """Set the speech rate"""
        self.engine.setProperty('rate', rate)
        
    def set_voice_volume(self, volume):
        """Set the voice volume"""
        self.engine.setProperty('volume', volume)
        
    def get_available_voices(self):
        """Get list of available voices"""
        voices = self.engine.getProperty('voices')
        return [(voice.id, voice.name) for voice in voices]
        
    def set_voice(self, voice_id):
        """Set a specific voice"""
        self.engine.setProperty('voice', voice_id)

    def clear_queue(self):
        """Clear any pending speech items from the queue."""
        try:
            while not self.speech_queue.empty():
                self.speech_queue.get_nowait()
        except Exception:
            pass

    def speak_now(self, text):
        """Immediately speak the latest text, cancelling anything pending."""
        if not text or text.strip() == "":
            return
        self.stop_speaking()
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        finally:
            self.is_speaking = False
