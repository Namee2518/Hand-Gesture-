# 🤟 GestureLearnAI Dashboard

A beautiful, real-time 2-way sign language communication system built with Gradio.

## ✨ Features

### 🎥 Sign to Voice
- **Real-time sign detection** using computer vision
- **Automatic speech synthesis** of detected signs
- **Live camera feed** with gesture recognition
- **Mirror mode** for natural interaction

### 🗣️ Voice to Sign
- **Speech recognition** with real-time processing
- **Intelligent phrase matching** (e.g., "thank you" vs "thanks")
- **Animated sign display** with GIF/MP4 support
- **Duplicate removal** - each word shown only once per sentence

### 🎨 Beautiful Interface
- **Modern, responsive design** with Gradio
- **Real-time status updates** and progress tracking
- **Intuitive controls** with clear visual feedback
- **Mobile-friendly** interface

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements_dashboard.txt
```

### 2. Run the Dashboard
```bash
python run_dashboard.py
```

### 3. Access the Interface
- **Local:** http://localhost:7860
- **Public URL:** Provided in terminal output

## 🎯 How to Use

### Sign to Voice Mode
1. Click **"🎥 Start Camera"**
2. Perform sign language gestures in front of the camera
3. The system will detect and speak the signs automatically
4. Click **"🛑 Stop Camera"** when done

### Voice to Sign Mode
1. Click **"🎤 Start Listening"**
2. Speak words or phrases (e.g., "hello thank you please")
3. Watch as the system displays corresponding sign animations
4. Click **"🛑 Stop Listening"** when done

## 📝 Supported Words & Phrases

### Basic Words
- hello, hi
- thank you, thanks
- please
- sorry
- help
- stop
- good

### Extended Phrases
- good morning
- good afternoon
- good evening
- good night
- goodbye

## 🛠️ Technical Details

### Architecture
- **Frontend:** Gradio (Python-based web framework)
- **Computer Vision:** OpenCV + MediaPipe
- **Speech Recognition:** SpeechRecognition library
- **Text-to-Speech:** pyttsx3
- **Real-time Processing:** Multi-threaded architecture

### Performance
- **Camera:** ~30 FPS processing
- **Audio:** Real-time speech recognition
- **Sign Display:** 2-second intervals per sign
- **Memory:** Efficient queue-based processing

### File Structure
```
├── dashboard.py              # Main dashboard application
├── run_dashboard.py          # Launcher script
├── requirements_dashboard.txt # Dependencies
├── assets/signs/             # Sign language assets
│   ├── mapping.json         # Word-to-file mapping
│   ├── HELLO.gif            # Sign animations
│   ├── THANK_YOU.mp4        # Video signs
│   └── ...
└── DASHBOARD_README.md       # This file
```

## 🔧 Configuration

### Customizing Sign Mappings
Edit `assets/signs/mapping.json`:
```json
{
  "hello": "HELLO.gif",
  "thank you": "THANK_YOU.mp4",
  "custom_word": "CUSTOM_SIGN.png"
}
```

### Supported Media Formats
- **Images:** PNG, JPG
- **Animations:** GIF
- **Videos:** MP4, AVI, MOV, MKV

### Adjusting Display Duration
In `dashboard.py`, modify:
```python
self.last_sign_change > 2.0  # Change 2.0 to desired seconds
```

## 🐛 Troubleshooting

### Camera Issues
- Ensure camera is not being used by another application
- Try different camera indices if camera 0 doesn't work
- Check camera permissions

### Audio Issues
- Ensure microphone is working and not muted
- Check audio permissions
- Try different audio devices

### Performance Issues
- Close other applications using camera/microphone
- Reduce camera resolution if needed
- Ensure sufficient RAM (4GB+ recommended)

### Dependencies Issues
```bash
# Reinstall dependencies
pip uninstall -r requirements_dashboard.txt -y
pip install -r requirements_dashboard.txt
```

## 🌟 Advanced Features

### Real-time Status Monitoring
- Camera status (ON/OFF)
- Audio status (ON/OFF)
- Current detections
- Queue status

### Intelligent Processing
- **Phrase prioritization** - Multi-word phrases checked first
- **Duplicate removal** - Each word shown only once
- **Smart normalization** - Handles various speech patterns
- **Error handling** - Graceful fallbacks for missing files

### Responsive Design
- **Mobile-friendly** interface
- **Real-time updates** without page refresh
- **Progress indicators** for long operations
- **Clear visual feedback** for all actions

## 🔮 Future Enhancements

- [ ] Custom sign training interface
- [ ] Multi-language support
- [ ] Sign language learning games
- [ ] Conversation history
- [ ] Export/import functionality
- [ ] Advanced gesture recognition
- [ ] Integration with external APIs

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the console output for error messages
3. Ensure all dependencies are properly installed
4. Verify camera and microphone permissions

## 🎉 Enjoy Your Sign Language Communication!

The GestureLearnAI Dashboard provides a powerful, user-friendly interface for 2-way sign language communication. Whether you're learning sign language, communicating with hearing-impaired individuals, or building accessibility tools, this dashboard offers a solid foundation for your needs.
