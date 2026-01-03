"""
Setup script for GestureLearnAI
"""

import subprocess
import sys
import os

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ All packages installed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Error installing packages: {e}")
        return False

def check_camera():
    """Check if camera is available"""
    print("Checking camera availability...")
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            print("✓ Camera is available!")
            cap.release()
            return True
        else:
            print("✗ Camera not available")
            return False
    except ImportError:
        print("✗ OpenCV not installed")
        return False

def main():
    """Main setup function"""
    print("GestureLearnAI Setup")
    print("=" * 50)
    
    # Install requirements
    if not install_requirements():
        print("Setup failed. Please install packages manually.")
        return
    
    # Check camera
    if not check_camera():
        print("Warning: Camera not available. Please check your camera connection.")
    
    print("\nSetup completed!")
    print("You can now run:")
    print("  python demo.py - for a simple demo")
    print("  python main.py - for the full application")

if __name__ == "__main__":
    main()
