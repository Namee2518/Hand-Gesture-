#!/usr/bin/env python3
"""
GestureLearnAI - Run Both Components
Runs both sign-to-voice and voice-to-sign simultaneously
"""

import subprocess
import sys
import time
import threading
import os

def run_sign_to_voice():
    """Run the sign-to-voice demo"""
    print("Starting Sign-to-Voice component...")
    try:
        subprocess.run([sys.executable, "demo.py"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running sign-to-voice: {e}")
    except KeyboardInterrupt:
        print("Sign-to-voice stopped")

def run_voice_to_sign():
    """Run the voice-to-sign demo"""
    print("Starting Voice-to-Sign component...")
    try:
        subprocess.run([sys.executable, "tools/s2s_demo.py", "--assets", "assets/signs"], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running voice-to-sign: {e}")
    except KeyboardInterrupt:
        print("Voice-to-sign stopped")

def main():
    """Main function to run both components"""
    print("GestureLearnAI - Bidirectional Communication")
    print("=" * 50)
    print("Starting both components...")
    print("Press Ctrl+C to stop both")
    print("=" * 50)
    
    # Check if required files exist
    if not os.path.exists("demo.py"):
        print("Error: demo.py not found!")
        return
    
    if not os.path.exists("tools/s2s_demo.py"):
        print("Error: tools/s2s_demo.py not found!")
        return
    
    if not os.path.exists("assets/signs"):
        print("Error: assets/signs directory not found!")
        return
    
    try:
        # Start both components in separate threads
        thread1 = threading.Thread(target=run_sign_to_voice)
        thread2 = threading.Thread(target=run_voice_to_sign)
        
        thread1.daemon = True
        thread2.daemon = True
        
        thread1.start()
        time.sleep(2)  # Wait 2 seconds before starting the second component
        thread2.start()
        
        # Wait for both threads
        thread1.join()
        thread2.join()
        
    except KeyboardInterrupt:
        print("\nStopping both components...")
        print("Goodbye!")

if __name__ == "__main__":
    main()
