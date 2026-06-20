# run.py
"""
Run script with all features enabled.
"""

import subprocess
import sys
import os

def check_dependencies():
    """Check and install required dependencies."""
    required = [
        'streamlit',
        'plotly',
        'pandas',
        'reportlab',
        'speechrecognition',
        'pyttsx3',
        'streamlit-webrtc',
        'python-dotenv'
    ]
    
    for package in required:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            print(f"Installing {package}...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", package])

def main():
    """Run the application."""
    print("🧠 Enhanced Multi-Agent Emotional Therapist")
    print("=" * 50)
    
    # Check dependencies
    print("📦 Checking dependencies...")
    check_dependencies()
    
    # Check .env file
    if not os.path.exists('.env'):
        print("⚠️ .env file not found. Creating template...")
        with open('.env', 'w') as f:
            f.write("GOOGLE_API_KEY=your_gemini_api_key_here\n")
        print("✅ Created .env file. Please add your Gemini API key.")
        return
    
    # Check API key
    with open('.env', 'r') as f:
        content = f.read()
        if 'your_gemini_api_key_here' in content:
            print("⚠️ Please replace 'your_gemini_api_key_here' with your actual API key in .env")
            return
    
    print("🚀 Starting the application...")
    print("📱 Open http://localhost:8501 in your browser")
    
    subprocess.run([
        sys.executable, "-m", "streamlit", "run", "app.py",
        "--server.port=8501",
        "--server.address=localhost",
        "--browser.gatherUsageStats", "false"
    ])

if __name__ == "__main__":
    main()