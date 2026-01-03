"""
Speech to Sign Translation Module
Converts speech or text input to sign language visuals with enhanced functionality
"""

import os
import cv2
import numpy as np
import json
import time
from PIL import Image
from speech_to_sign import SpeechToSign

class SpeechToSignTranslator:
    def __init__(self, assets_dir='assets/signs'):
        self.assets_dir = assets_dir
        self.s2s = SpeechToSign()
        
        # Display settings
        self.sentence_mode = True
        self.sign_display_duration = 2.0
        
        # State variables
        self.sign_queue = []
        self.current_sign_idx = 0
        self.last_sign_change_ts = 0
        self.last_text = ''
        self.last_text_shown_ts = 0
        self.gif_idx = 0
        self.last_ts = 0
        
        # Load mappings
        self.mapping = self.load_mapping()
        
        # Current display state
        self.current_image = None
        self.current_path = None
        self.status_message = ""
        
    def load_mapping(self):
        """Load word-to-sign mapping from JSON file"""
        DEFAULT_MAP = {
            'hello': 'HELLO.png',
            'hi': 'HELLO.png',
            'thank you': 'THANK_YOU.png',
            'thanks': 'THANK_YOU.png',
            'please': 'PLEASE.png',
            'sorry': 'SORRY.png',
            'help': 'HELP.png',
            'stop': 'STOP.png',
            'good': 'GOOD.png',
        }
        
        path = os.path.join(self.assets_dir, 'mapping.json')
        if os.path.exists(path):
            try:
                with open(path, 'r') as f:
                    return json.load(f)
            except Exception:
                return DEFAULT_MAP
        return DEFAULT_MAP
    
    def load_frame(self, path, frame_idx=0):
        """Load an image frame from various file formats"""
        if not path:
            return None
            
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
    
    def start(self):
        """Start speech recognition"""
        self.s2s.start_listening()
        
    def stop(self):
        """Stop speech recognition"""
        self.s2s.stop_listening()
    
    def process_text(self, text):
        """Process text input and queue corresponding signs"""
        if not text:
            return False
            
        # Normalize text
        t = text.lower().strip()
        t = t.replace('.', '').replace(',', '').replace('!', '').replace('?', '').replace(';', '')
        t = t.replace('"', '').replace("'", '').replace('(', '').replace(')', '')
        t = ' '.join(t.split())
        
        if self.sentence_mode:
            # Handle sentences: split into words and queue signs
            words = t.split()
            self.sign_queue = []
            seen_words = set()
            
            # Process words and phrases
            i = 0
            while i < len(words):
                # Try multi-word phrases first
                phrase_found = False
                for phrase_len in range(min(3, len(words) - i), 0, -1):
                    phrase = ' '.join(words[i:i + phrase_len])
                    if phrase in self.mapping and phrase not in seen_words:
                        fname = self.mapping[phrase]
                        path = os.path.join(self.assets_dir, fname)
                        if os.path.exists(path):
                            self.sign_queue.append(path)
                            seen_words.add(phrase)
                            i += phrase_len
                            phrase_found = True
                            break
                
                # If no phrase found, try single word
                if not phrase_found:
                    word = words[i]
                    if word in self.mapping and word not in seen_words:
                        fname = self.mapping[word]
                        path = os.path.join(self.assets_dir, fname)
                        if os.path.exists(path):
                            self.sign_queue.append(path)
                            seen_words.add(word)
                    i += 1
            
            if self.sign_queue:
                self.current_sign_idx = 0
                self.last_sign_change_ts = time.time()
                self.current_path = self.sign_queue[0]
                self.gif_idx = 0
                self.current_image = self.load_frame(self.current_path, self.gif_idx)
                self.last_text = t
                self.last_text_shown_ts = time.time()
                return True
        else:
            # Single word/phrase mode
            if t in self.mapping:
                fname = self.mapping[t]
                path = os.path.join(self.assets_dir, fname)
                if os.path.exists(path):
                    self.current_path = path
                    self.gif_idx = 0
                    self.current_image = self.load_frame(path, self.gif_idx)
                    self.last_text = t
                    self.last_text_shown_ts = time.time()
                    self.last_ts = time.time()
                    return True
        
        return False
    
    def update(self):
        """Update the current display state"""
        # Check for new speech input
        text = self.s2s.get_text_nowait()
        if text:
            self.process_text(text)
        
        # Update status
        status = self.s2s.get_status()
        self.status_message = f"Mic: {'ON' if status.get('listening') else 'idle'} | Backend: {status.get('backend')}"
        if status.get('last_error'):
            self.status_message += f" | Err: {status.get('last_error')}"
        
        # Handle sentence mode: cycle through signs
        if self.sentence_mode and self.sign_queue and (time.time() - self.last_sign_change_ts) > self.sign_display_duration:
            self.current_sign_idx = (self.current_sign_idx + 1) % len(self.sign_queue)
            self.current_path = self.sign_queue[self.current_sign_idx]
            self.gif_idx = 0
            self.current_image = self.load_frame(self.current_path, self.gif_idx)
            self.last_sign_change_ts = time.time()
        
        # Update animated content
        if self.current_path and (self.current_path.lower().endswith('.gif') or \
           self.current_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))) and \
           (time.time() - self.last_ts) > 0.12:
            self.gif_idx += 1
            frm = self.load_frame(self.current_path, self.gif_idx)
            if frm is not None:
                self.current_image = frm
            self.last_ts = time.time()
    
    def get_display_info(self):
        """Get current display information"""
        result = {
            'image': self.current_image,
            'status': self.status_message,
            'text': self.last_text if time.time() - self.last_text_shown_ts < 3.0 else '',
            'progress': None
        }
        
        if self.sentence_mode and self.sign_queue:
            result['progress'] = {
                'current': self.current_sign_idx + 1,
                'total': len(self.sign_queue),
                'sign': os.path.splitext(os.path.basename(self.sign_queue[self.current_sign_idx]))[0]
            }
            
        return result
    
    def create_display_frame(self, width=640, height=480):
        """Create a display frame with current state"""
        info = self.get_display_info()
        
        if info['image'] is not None:
            view = info['image'].copy()
        else:
            view = np.full((height, width, 3), 255, dtype=np.uint8)
            mode_text = 'Sentence mode' if self.sentence_mode else 'Word mode'
            cv2.putText(view, f'{mode_text} - Say: hello/please/thanks/help/stop...', 
                       (30, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
            
        # Add text overlays
        if info['text']:
            cv2.putText(view, info['text'], (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 120, 0), 3)
            
        if info['progress']:
            prog = info['progress']
            cv2.putText(view, f"Sign {prog['current']}/{prog['total']}: {prog['sign']}", 
                       (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Progress bar
            bar_width = 200
            bar_height = 10
            bar_x, bar_y = 30, 110
            cv2.rectangle(view, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (100, 100, 100), -1)
            progress = prog['current'] / prog['total']
            cv2.rectangle(view, (bar_x, bar_y), 
                         (bar_x + int(bar_width * progress), bar_y + bar_height), (0, 255, 0), -1)
            
        cv2.putText(view, info['status'], (30, height-40), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (50,50,50), 1)
                   
        return view