#!/usr/bin/env python3
"""
GestureLearnAI - Real Beautiful Dashboard Launcher
Launches the dashboard with REAL camera and microphone data
"""

import subprocess
import sys
import webbrowser
import time
import os

def main():
    """Main launcher function"""
    print("🎨 GestureLearnAI - REAL Beautiful Dashboard")
    print("=" * 60)
    print("🔥 This dashboard uses REAL camera and microphone data!")
    print("🎯 No simulated data - actual sign detection and speech recognition!")
    print("=" * 60)
    
    # Check if required files exist
    if not os.path.exists("assets/signs/mapping.json"):
        print("❌ mapping.json not found!")
        print("Please make sure the sign mapping file exists.")
        sys.exit(1)
    
    print("✅ All checks passed!")
    print("🚀 Starting REAL beautiful dashboard...")
    print("📱 The dashboard will open in your browser automatically")
    print("🌐 You can also access it at: http://localhost:5000")
    print("=" * 60)
    
    try:
        # Start the Flask backend
        print("🔥 Starting Flask backend with REAL data...")
        subprocess.Popen([sys.executable, "real_beautiful_dashboard.py"])
        
        # Wait a moment for the server to start
        time.sleep(3)
        
        # Open browser
        print("🌐 Opening browser...")
        webbrowser.open('http://localhost:5000')
        
        print("🎉 REAL Beautiful dashboard is now running!")
        print("📋 REAL Features:")
        print("   🎥 REAL camera feed with actual sign detection")
        print("   🗣️ REAL speech recognition with actual microphone")
        print("   🎨 Stunning gradient interface")
        print("   📱 Mobile-responsive design")
        print("   ⚡ Real-time status updates")
        print("   🔄 Bidirectional REAL communication")
        print("\n💡 Press Ctrl+C to stop the server")
        print("🎯 Now you'll see REAL detections, not simulated ones!")
        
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
