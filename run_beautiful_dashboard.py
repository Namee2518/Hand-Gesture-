#!/usr/bin/env python3
"""
GestureLearnAI - Beautiful Dashboard Launcher
Launches the stunning eye-catching frontend
"""

import subprocess
import sys
import webbrowser
import time
import os

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import flask
        import flask_cors
        import cv2
        import numpy
        import PIL
        print("✅ All dependencies are installed!")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please install dependencies with:")
        print("pip install flask flask-cors opencv-python numpy pillow")
        return False

def main():
    """Main launcher function"""
    print("🎨 GestureLearnAI - Beautiful Dashboard")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check if assets directory exists
    if not os.path.exists("assets/signs"):
        print("❌ Assets directory not found!")
        print("Please make sure you're running this from the project root directory.")
        sys.exit(1)
    
    # Check if mapping.json exists
    if not os.path.exists("assets/signs/mapping.json"):
        print("❌ mapping.json not found!")
        print("Please make sure the sign mapping file exists.")
        sys.exit(1)
    
    print("✅ All checks passed!")
    print("🚀 Starting beautiful dashboard...")
    print("📱 The dashboard will open in your browser automatically")
    print("🌐 You can also access it at: http://localhost:5000")
    print("=" * 50)
    
    try:
        # Start the Flask backend
        print("🔥 Starting Flask backend...")
        subprocess.Popen([sys.executable, "beautiful_backend.py"])
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Open browser
        print("🌐 Opening browser...")
        webbrowser.open('http://localhost:5000')
        
        print("🎉 Beautiful dashboard is now running!")
        print("📋 Features:")
        print("   🎥 Real-time sign detection with camera")
        print("   🗣️ Speech recognition with sign display")
        print("   🎨 Stunning gradient interface")
        print("   📱 Mobile-responsive design")
        print("   ⚡ Real-time status updates")
        print("   🔄 Bidirectional communication")
        print("\n💡 Press Ctrl+C to stop the server")
        
        # Keep the script running
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\n👋 Dashboard stopped by user")
            
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
