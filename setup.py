#!/usr/bin/env python3
"""
Setup script for Feedback Automation App
"""

import os
import sys
import subprocess
import shutil
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible."""
    if sys.version_info < (3, 7):
        print("❌ Python 3.7 or higher is required")
        sys.exit(1)
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")

def install_dependencies():
    """Install Python dependencies."""
    print("📦 Installing Python dependencies...")
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"], 
                      check=True)
        print("✅ Dependencies installed successfully")
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install dependencies: {e}")
        sys.exit(1)

def check_ffmpeg():
    """Check if FFmpeg is installed."""
    print("🎬 Checking FFmpeg installation...")
    try:
        subprocess.run(["ffmpeg", "-version"], capture_output=True, check=True)
        print("✅ FFmpeg is installed")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ FFmpeg is not installed")
        print("\n📋 To install FFmpeg:")
        print("  Windows: Download from https://ffmpeg.org/download.html")
        print("  macOS: brew install ffmpeg")
        print("  Linux: sudo apt install ffmpeg (Ubuntu/Debian)")
        return False

def create_env_file():
    """Create .env file if it doesn't exist."""
    env_file = Path(".env")
    if env_file.exists():
        print("✅ .env file already exists")
        return
    
    print("📝 Creating .env file...")
    env_content = """# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Google Cloud Configuration
YOUTUBE_CLIENT_SECRETS_FILE=client_secrets.json

# Application Settings
DEFAULT_VIDEO_PRIVACY=unlisted
DEFAULT_AUDIO_FORMAT=wav
DEFAULT_AUDIO_SAMPLE_RATE=16000
DEFAULT_AUDIO_CHANNELS=1

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=feedback_automation.log
"""
    
    with open(env_file, "w") as f:
        f.write(env_content)
    
    print("✅ .env file created")
    print("⚠️  Please edit .env file and add your API keys")

def check_google_credentials():
    """Check if Google credentials file exists."""
    creds_file = Path("client_secrets.json")
    if creds_file.exists():
        print("✅ Google credentials file found")
        return True
    else:
        print("❌ Google credentials file not found")
        print("\n📋 To set up Google credentials:")
        print("  1. Go to https://console.cloud.google.com/")
        print("  2. Create a new project or select existing one")
        print("  3. Enable YouTube Data API v3")
        print("  4. Create OAuth 2.0 credentials")
        print("  5. Download and save as 'client_secrets.json'")
        return False

def main():
    """Main setup function."""
    print("🚀 Setting up Feedback Automation App...\n")
    
    # Check Python version
    check_python_version()
    
    # Install dependencies
    install_dependencies()
    
    # Check FFmpeg
    ffmpeg_ok = check_ffmpeg()
    
    # Create .env file
    create_env_file()
    
    # Check Google credentials
    google_ok = check_google_credentials()
    
    print("\n" + "="*50)
    print("📋 Setup Summary:")
    print(f"  Python: ✅")
    print(f"  Dependencies: ✅")
    print(f"  FFmpeg: {'✅' if ffmpeg_ok else '❌'}")
    print(f"  .env file: ✅")
    print(f"  Google credentials: {'✅' if google_ok else '❌'}")
    
    if not ffmpeg_ok or not google_ok:
        print("\n⚠️  Some components are missing. Please install them before using the app.")
    else:
        print("\n🎉 Setup completed successfully!")
        print("\n📖 Next steps:")
        print("  1. Edit .env file and add your OpenAI API key")
        print("  2. Test the app: python feedback_automation.py --help")
        print("  3. Process a video: python feedback_automation.py --video video.mp4 --company 'Company Name'")

if __name__ == "__main__":
    main() 