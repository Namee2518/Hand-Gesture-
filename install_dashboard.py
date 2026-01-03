#!/usr/bin/env python3
"""
GestureLearnAI Dashboard Installation Script
Automatically installs all required dependencies
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors"""
    print(f"📦 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed:")
        print(f"Error: {e.stderr}")
        return False

def check_python_version():
    """Check if Python version is compatible"""
    version = sys.version_info
    if version.major < 3 or (version.major == 3 and version.minor < 8):
        print("❌ Python 3.8 or higher is required")
        print(f"Current version: {version.major}.{version.minor}.{version.micro}")
        return False
    print(f"✅ Python version {version.major}.{version.minor}.{version.micro} is compatible")
    return True

def install_dependencies():
    """Install all required dependencies"""
    print("🚀 Installing GestureLearnAI Dashboard dependencies...")
    print("=" * 60)
    
    # Check Python version
    if not check_python_version():
        return False
    
    # Upgrade pip
    if not run_command(f"{sys.executable} -m pip install --upgrade pip", "Upgrading pip"):
        return False
    
    # Install requirements
    if not run_command(f"{sys.executable} -m pip install -r requirements_dashboard.txt", "Installing dashboard dependencies"):
        return False
    
    print("=" * 60)
    print("🎉 Installation completed successfully!")
    print("🚀 You can now run the dashboard with: python run_dashboard.py")
    return True

def verify_installation():
    """Verify that all dependencies are properly installed"""
    print("\n🔍 Verifying installation...")
    
    required_modules = [
        'gradio',
        'cv2',
        'mediapipe',
        'numpy',
        'tensorflow',
        'PIL',
        'pyttsx3',
        'speech_recognition'
    ]
    
    missing_modules = []
    for module in required_modules:
        try:
            if module == 'cv2':
                import cv2
            elif module == 'PIL':
                import PIL
            elif module == 'speech_recognition':
                import speech_recognition
            else:
                __import__(module)
            print(f"✅ {module}")
        except ImportError:
            print(f"❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"\n❌ Missing modules: {', '.join(missing_modules)}")
        return False
    
    print("\n✅ All dependencies verified successfully!")
    return True

def main():
    """Main installation function"""
    print("🤟 GestureLearnAI Dashboard Installer")
    print("=" * 60)
    
    # Check if requirements file exists
    if not os.path.exists("requirements_dashboard.txt"):
        print("❌ requirements_dashboard.txt not found!")
        print("Please make sure you're running this from the project root directory.")
        return False
    
    # Install dependencies
    if not install_dependencies():
        print("\n❌ Installation failed!")
        return False
    
    # Verify installation
    if not verify_installation():
        print("\n❌ Verification failed!")
        return False
    
    print("\n🎉 GestureLearnAI Dashboard is ready to use!")
    print("📖 Read DASHBOARD_README.md for usage instructions")
    print("🚀 Run: python run_dashboard.py")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
