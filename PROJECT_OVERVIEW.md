# GestureLearnAI - Project Overview

## 🎯 Problem Statement
Hearing-impaired students face significant communication barriers in mainstream classrooms due to the lack of real-time translation tools for sign language.

## 💡 Solution
GestureLearnAI is an AI-powered system that uses computer vision to recognize sign language gestures in real-time and translate them into spoken or written text for teachers and peers.

## 🚀 Key Features

### ✅ Implemented (Phase 1 - Sign to Text/Speech)
- **Real-time Sign Detection**: Uses MediaPipe for hand landmark detection
- **Gesture Recognition**: Rule-based system for common ASL gestures
- **Text-to-Speech**: Converts detected gestures to spoken text
- **User Interface**: Clean, intuitive GUI with camera feed and results
- **Gesture History**: Tracks and displays detection history
- **Adjustable Settings**: Customizable speech rate and volume

### 🔄 Planned (Phase 2 - Text/Speech to Sign)
- **Speech Recognition**: Convert teacher speech to text
- **Animated Sign Display**: Show animated sign language representations
- **Two-way Communication**: Complete bidirectional translation system

## 🏗️ Technical Architecture

### Core Components
1. **`main.py`** - Application entry point and main controller
2. **`sign_detector.py`** - Computer vision and gesture detection
3. **`text_to_speech.py`** - Text-to-speech conversion
4. **`ui_interface.py`** - User interface and display
5. **`demo.py`** - Simple demonstration script

### Technologies Used
- **Computer Vision**: OpenCV, MediaPipe
- **Machine Learning**: TensorFlow, Keras (for future model training)
- **Text-to-Speech**: pyttsx3
- **GUI**: Tkinter
- **Image Processing**: PIL (Pillow)

## 📁 Project Structure
```
kln_hackathon/
├── main.py                 # Main application
├── sign_detector.py        # Sign detection module
├── text_to_speech.py       # TTS module
├── ui_interface.py         # GUI module
├── demo.py                 # Simple demo
├── setup.py                # Installation script
├── requirements.txt        # Dependencies
├── README.md               # Project description
├── INSTALLATION.md         # Installation guide
├── PROJECT_OVERVIEW.md     # This file
├── models/                 # ML models directory
└── data/                   # Training data directory
```

## 🎮 How to Use

### Quick Start
1. Install dependencies: `python setup.py`
2. Run demo: `python demo.py`
3. Run full app: `python main.py`

### Using the Application
1. **Start Camera**: Click "Start Camera" button
2. **Make Gestures**: Position your hand in front of the camera
3. **View Results**: See detected gestures in real-time
4. **Listen**: Hear the text-to-speech output
5. **Track History**: View all detected gestures in the history panel

## 🔧 Supported Gestures

The system currently recognizes:
- **Basic Hand Shapes**: Open hand, closed fist, pointing
- **Finger Counts**: 1-5 fingers
- **Common Gestures**: Thumbs up, peace sign, etc.
- **ASL Basics**: Hello, thank you, yes, no, please, sorry, help, stop

## 🚀 Future Enhancements

### Phase 2 Features
- **Speech-to-Sign**: Convert spoken words to animated signs
- **Advanced Gestures**: More complex ASL vocabulary
- **Machine Learning**: Train custom models for better accuracy
- **Multi-language Support**: Support for different sign languages
- **Mobile App**: iOS/Android versions

### Technical Improvements
- **Model Training**: Collect and train on real ASL data
- **Performance Optimization**: Faster processing and lower latency
- **Cloud Integration**: Online model updates and sharing
- **Accessibility Features**: High contrast, large text options

## 🏆 Hackathon Impact

This project addresses a critical need in educational accessibility:
- **Immediate Impact**: Helps hearing-impaired students communicate in classrooms
- **Scalable Solution**: Can be deployed in schools nationwide
- **Open Source**: Free and accessible to all educational institutions
- **Extensible**: Foundation for more advanced sign language AI systems

## 📊 Success Metrics
- **Accuracy**: >80% gesture recognition accuracy
- **Latency**: <500ms detection to speech delay
- **Usability**: Intuitive interface requiring no training
- **Accessibility**: Works with standard webcams and computers

## 🤝 Contributing
This is a hackathon project designed to demonstrate the potential of AI in educational accessibility. The codebase is structured for easy extension and improvement.

## 📞 Support
For technical issues or questions:
1. Check `INSTALLATION.md` for setup problems
2. Run `python demo.py` to test basic functionality
3. Ensure camera permissions are granted
4. Verify all dependencies are installed correctly
