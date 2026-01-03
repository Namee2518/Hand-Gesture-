"""
Simple demo: recognize speech and display mapped sign images in a window.

Usage:
  python tools/s2s_demo.py --assets assets/signs
"""

import argparse
import os
import sys
import time
import json
import pathlib
import numpy as np
import cv2
from PIL import Image

# Ensure project root is on sys.path so we can import speech_to_sign when running from tools/
PROJECT_ROOT = pathlib.Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from speech_to_sign import SpeechToSign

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

def load_mapping(assets_dir):
    path = os.path.join(assets_dir, 'mapping.json')
    if os.path.exists(path):
        try:
            with open(path, 'r') as f:
                m = json.load(f)
                return m
        except Exception:
            return DEFAULT_MAP
    return DEFAULT_MAP

def load_frame(path, frame_idx=0):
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

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--assets', required=True, help='Folder with sign images and mapping.json')
    args = ap.parse_args()

    s2s = SpeechToSign()
    s2s.start_listening()

    cv2.namedWindow('Speech→Sign', cv2.WINDOW_NORMAL)
    mapping = load_mapping(args.assets)
    last_path = None
    last_img = None
    gif_idx = 0
    last_text = ''
    last_ts = 0.0
    last_text_shown_ts = 0.0
    sentence_mode = True  # Set to True to handle sentences
    sign_queue = []  # Queue of signs to display
    current_sign_idx = 0
    sign_display_duration = 2.0  # seconds per sign (increased for better viewing)
    last_sign_change_ts = 0.0

    try:
        while True:
            text = s2s.get_text_nowait()
            if text:
                t = text.lower().strip()
                # Enhanced phrase normalization
                t = t.replace('.', '').replace(',', '').replace('!', '').replace('?', '').replace(';', '')
                t = t.replace('"', '').replace("'", '').replace('(', '').replace(')', '')
                # Remove extra whitespace
                t = ' '.join(t.split())
                print(f"Heard: {t}")
                
                if sentence_mode:
                    # Handle sentences: split into words and queue signs efficiently
                    words = t.split()
                    sign_queue = []
                    seen_words = set()  # Track words to avoid duplicates
                    
                    # Process words and phrases (check for multi-word phrases first)
                    i = 0
                    while i < len(words):
                        # Try multi-word phrases first (up to 3 words)
                        phrase_found = False
                        for phrase_len in range(min(3, len(words) - i), 0, -1):
                            phrase = ' '.join(words[i:i + phrase_len])
                            if phrase in mapping and phrase not in seen_words:
                                fname = mapping[phrase]
                                path = os.path.join(args.assets, fname)
                                if os.path.exists(path):
                                    sign_queue.append(path)
                                    seen_words.add(phrase)
                                    i += phrase_len
                                    phrase_found = True
                                    break
                        
                        # If no phrase found, try single word
                        if not phrase_found:
                            word = words[i]
                            if word in mapping and word not in seen_words:
                                fname = mapping[word]
                                path = os.path.join(args.assets, fname)
                                if os.path.exists(path):
                                    sign_queue.append(path)
                                    seen_words.add(word)
                            i += 1
                    
                    if sign_queue:
                        current_sign_idx = 0
                        last_sign_change_ts = time.time()
                        last_path = sign_queue[0]
                        gif_idx = 0
                        last_img = load_frame(last_path, gif_idx)
                        last_text = t
                        last_text_shown_ts = time.time()
                        print(f"Queued {len(sign_queue)} unique signs: {[os.path.basename(p) for p in sign_queue]}")
                        print(f"Processed words: {words}")
                        print(f"Found signs for: {list(seen_words)}")
                else:
                    # Single word/phrase mode (original behavior)
                    if t in mapping:
                        fname = mapping[t]
                    else:
                        # try first token
                        tok = t.split()[0]
                        fname = mapping.get(tok)
                    if fname:
                        path = os.path.join(args.assets, fname)
                        if os.path.exists(path):
                            last_path = path
                            gif_idx = 0
                            last_img = load_frame(path, gif_idx)
                            last_text = t
                            last_ts = time.time()
                            last_text_shown_ts = last_ts
                    else:
                        # No mapping, still display what we heard
                        last_text = t
                        last_text_shown_ts = time.time()

            status = s2s.get_status()
            listening_txt = f"Mic: {'ON' if status.get('listening') else 'idle'} | Backend: {status.get('backend')}"
            err = status.get('last_error')
            if err:
                listening_txt += f" | Err: {err}"

            # Handle sentence mode: cycle through signs
            if sentence_mode and sign_queue and (time.time() - last_sign_change_ts) > sign_display_duration:
                current_sign_idx = (current_sign_idx + 1) % len(sign_queue)
                last_path = sign_queue[current_sign_idx]
                gif_idx = 0
                last_img = load_frame(last_path, gif_idx)
                last_sign_change_ts = time.time()

            if last_img is not None:
                view = last_img.copy()
                # advance gif/video frames slowly
                if last_path and (last_path.lower().endswith('.gif') or last_path.lower().endswith(('.mp4', '.avi', '.mov', '.mkv'))) and (time.time() - last_ts) > 0.12:
                    gif_idx += 1
                    frm = load_frame(last_path, gif_idx)
                    if frm is not None:
                        last_img = frm
                    last_ts = time.time()
            else:
                # Create a white canvas
                view = np.full((480, 640, 3), 255, dtype=np.uint8)
                mode_text = 'Sentence mode' if sentence_mode else 'Word mode'
                cv2.putText(view, f'{mode_text} - Say: hello/please/thanks/help/stop...', (30, 60),
                            cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 0), 2)
                if sentence_mode:
                    cv2.putText(view, 'Try: "hello thank you please help"', (30, 100),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)

            # Show the last heard text prominently for 3 seconds
            if last_text and (time.time() - last_text_shown_ts) < 3.0:
                cv2.putText(view, last_text, (30, 40), cv2.FONT_HERSHEY_SIMPLEX, 1.0, (0, 120, 0), 3)
                if sentence_mode and sign_queue:
                    current_sign_name = os.path.splitext(os.path.basename(sign_queue[current_sign_idx]))[0]
                    cv2.putText(view, f"Sign {current_sign_idx + 1}/{len(sign_queue)}: {current_sign_name}", (30, 80),
                                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                    # Show progress bar
                    bar_width = 200
                    bar_height = 10
                    bar_x, bar_y = 30, 110
                    cv2.rectangle(view, (bar_x, bar_y), (bar_x + bar_width, bar_y + bar_height), (100, 100, 100), -1)
                    progress = (current_sign_idx + 1) / len(sign_queue)
                    cv2.rectangle(view, (bar_x, bar_y), (bar_x + int(bar_width * progress), bar_y + bar_height), (0, 255, 0), -1)
            cv2.putText(view, listening_txt, (30, 440), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (50,50,50), 1)

            cv2.imshow('Speech→Sign', view)
            if cv2.waitKey(10) & 0xFF == ord('q'):
                break
    finally:
        s2s.stop_listening()
        cv2.destroyAllWindows()

if __name__ == '__main__':
    main()


