# GestureLearnAI Installation Guide

## Quick Start

1. **Install Python 3.8 or higher** (if not already installed)
   - Download from https://python.org
   - Make sure to check "Add Python to PATH" during installation

2. **Run the setup script**
   ```bash
   python setup.py
   ```

3. **Test the system**
   ```bash
   python demo.py
   ```

## Manual Installation

If the setup script doesn't work, follow these steps:

1. **Install dependencies**
   ```bash
   pip install opencv-python==4.8.1.78
   pip install mediapipe==0.10.7
   pip install numpy==1.24.3
   pip install tensorflow==2.13.0
   pip install keras==2.13.1
   pip install pyttsx3==2.90
   pip install Pillow==10.0.0
   pip install scikit-learn==1.3.0
   pip install matplotlib==3.7.2
   ```

2. **Test camera access**
   ```bash
   python -c "import cv2; cap = cv2.VideoCapture(0); print('Camera available:', cap.isOpened()); cap.release()"
   ```

## Running the Application

### Simple Demo
```bash
python demo.py
```
- Shows camera feed with basic gesture detection
- Press 'q' to quit

### Full Application
```bash
python main.py
```
- Complete GUI with camera feed, detection results, and text-to-speech
- Start/stop camera controls
- Settings for speech rate and volume
- Detection history

## Troubleshooting

### Camera Issues
- Make sure your camera is connected and not being used by another application
- Try different camera indices (0, 1, 2) in the code if camera 0 doesn't work

### Installation Issues
- Make sure you have the latest pip: `pip install --upgrade pip`
- On Windows, you might need Visual C++ Build Tools for some packages
- Try installing packages one by one if batch installation fails

### Performance Issues
- Close other applications using the camera
- Reduce camera resolution in the code if needed
- Make sure you have sufficient RAM (4GB+ recommended)

## System Requirements

- **OS**: Windows 10/11, macOS 10.14+, or Linux
- **Python**: 3.8 or higher
- **RAM**: 4GB minimum, 8GB recommended
- **Camera**: USB webcam or built-in camera
- **Storage**: 2GB free space

## Features

- Real-time sign language gesture detection
- Text-to-speech conversion
- User-friendly GUI
- Gesture history tracking
- Adjustable speech settings
- Support for common ASL gestures

## Next Steps

After successful installation:
1. Run `python demo.py` to test basic functionality
2. Run `python main.py` for the full application
3. Position your hand in front of the camera
4. Make sign language gestures
5. Watch the system detect and translate them to text and speech
