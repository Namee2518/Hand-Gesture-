#!/usr/bin/env python3
"""
GestureLearnAI Dashboard Launcher
Simple script to launch the interactive dashboard
"""

import sys
import os
import subprocess

def check_dependencies():
    """Check if required dependencies are installed"""
    try:
        import gradio
        import cv2
        import mediapipe
        import numpy
        import tensorflow
        import PIL
        import pyttsx3
        print("All dependencies are installed!")
        return True
    except ImportError as e:
        print(f"Missing dependency: {e}")
        print("Please install dependencies with:")
        print("pip install -r requirements_dashboard.txt")
        return False

def main():
    """Main launcher function"""
    print("Starting GestureLearnAI Dashboard...")
    print("=" * 50)
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check if assets directory exists
    if not os.path.exists("assets/signs"):
        print("Assets directory not found!")
        print("Please make sure you're running this from the project root directory.")
        sys.exit(1)
    
    # Check if mapping.json exists
    if not os.path.exists("assets/signs/mapping.json"):
        print("mapping.json not found!")
        print("Please make sure the sign mapping file exists.")
        sys.exit(1)
    
    print("All checks passed!")
    print("Starting dashboard...")
    print("The dashboard will open in your browser")
    print("You can also access it via the provided public URL")
    print("=" * 50)
    
    try:
        # Import and run the dashboard
        from dashboard import create_interface
        interface = create_interface()
        interface.launch(
            server_name="0.0.0.0",
            server_port=7860,
            share=True,
            show_error=True,
            quiet=False
        )
    except KeyboardInterrupt:
        print("\nDashboard stopped by user")
    except Exception as e:
        print(f"Error starting dashboard: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
