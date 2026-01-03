#!/usr/bin/env python3
"""
GestureLearnAI Dashboard Test Script
Tests the dashboard functionality without launching the full interface
"""

import sys
import os
import time

def test_imports():
    """Test if all required modules can be imported"""
    print("🔍 Testing imports...")
    
    try:
        import gradio as gr
        print("✅ Gradio imported successfully")
    except ImportError as e:
        print(f"❌ Gradio import failed: {e}")
        return False
    
    try:
        import cv2
        print("✅ OpenCV imported successfully")
    except ImportError as e:
        print(f"❌ OpenCV import failed: {e}")
        return False
    
    try:
        import mediapipe as mp
        print("✅ MediaPipe imported successfully")
    except ImportError as e:
        print(f"❌ MediaPipe import failed: {e}")
        return False
    
    try:
        import numpy as np
        print("✅ NumPy imported successfully")
    except ImportError as e:
        print(f"❌ NumPy import failed: {e}")
        return False
    
    try:
        import tensorflow as tf
        print("✅ TensorFlow imported successfully")
    except ImportError as e:
        print(f"❌ TensorFlow import failed: {e}")
        return False
    
    try:
        from PIL import Image
        print("✅ Pillow imported successfully")
    except ImportError as e:
        print(f"❌ Pillow import failed: {e}")
        return False
    
    try:
        import pyttsx3
        print("✅ pyttsx3 imported successfully")
    except ImportError as e:
        print(f"❌ pyttsx3 import failed: {e}")
        return False
    
    return True

def test_camera():
    """Test camera availability"""
    print("\n📷 Testing camera...")
    
    try:
        import cv2
        cap = cv2.VideoCapture(0)
        if cap.isOpened():
            ret, frame = cap.read()
            if ret:
                print("✅ Camera is working and can capture frames")
                cap.release()
                return True
            else:
                print("❌ Camera opened but cannot capture frames")
                cap.release()
                return False
        else:
            print("❌ Camera could not be opened")
            return False
    except Exception as e:
        print(f"❌ Camera test failed: {e}")
        return False

def test_audio():
    """Test audio system"""
    print("\n🎤 Testing audio system...")
    
    try:
        import pyttsx3
        engine = pyttsx3.init()
        voices = engine.getProperty('voices')
        if voices:
            print(f"✅ Text-to-speech engine initialized with {len(voices)} voices")
            engine.stop()
            return True
        else:
            print("❌ No voices found for text-to-speech")
            return False
    except Exception as e:
        print(f"❌ Audio test failed: {e}")
        return False

def test_assets():
    """Test if required assets exist"""
    print("\n📁 Testing assets...")
    
    # Check assets directory
    if not os.path.exists("assets/signs"):
        print("❌ assets/signs directory not found")
        return False
    print("✅ assets/signs directory exists")
    
    # Check mapping file
    if not os.path.exists("assets/signs/mapping.json"):
        print("❌ mapping.json not found")
        return False
    print("✅ mapping.json exists")
    
    # Check if any sign files exist
    sign_files = []
    for file in os.listdir("assets/signs"):
        if file.endswith(('.png', '.jpg', '.gif', '.mp4', '.avi', '.mov', '.mkv')):
            sign_files.append(file)
    
    if not sign_files:
        print("❌ No sign files found in assets/signs")
        return False
    
    print(f"✅ Found {len(sign_files)} sign files: {', '.join(sign_files[:5])}{'...' if len(sign_files) > 5 else ''}")
    return True

def test_dashboard_import():
    """Test if dashboard can be imported"""
    print("\n🤟 Testing dashboard import...")
    
    try:
        from dashboard import GestureLearnDashboard
        print("✅ Dashboard class imported successfully")
        
        # Try to create an instance
        dashboard = GestureLearnDashboard()
        print("✅ Dashboard instance created successfully")
        
        # Test sign mapping loading
        mapping = dashboard.load_sign_mapping()
        if mapping:
            print(f"✅ Sign mapping loaded with {len(mapping)} entries")
        else:
            print("❌ Sign mapping is empty")
            return False
        
        return True
    except Exception as e:
        print(f"❌ Dashboard import failed: {e}")
        return False

def main():
    """Main test function"""
    print("🧪 GestureLearnAI Dashboard Test Suite")
    print("=" * 50)
    
    tests = [
        ("Import Test", test_imports),
        ("Camera Test", test_camera),
        ("Audio Test", test_audio),
        ("Assets Test", test_assets),
        ("Dashboard Test", test_dashboard_import)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        if test_func():
            passed += 1
        else:
            print(f"❌ {test_name} failed")
    
    print("\n" + "="*50)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Dashboard is ready to use.")
        print("🚀 Run: python run_dashboard.py")
        return True
    else:
        print("❌ Some tests failed. Please check the errors above.")
        print("💡 Try running: python install_dashboard.py")
        return False

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
