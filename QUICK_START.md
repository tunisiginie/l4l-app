# Quick Start Guide - Feedback Automation App

## 🚀 Get Started in 5 Minutes

### Step 1: Install FFmpeg (Required)

**Windows:**
1. Download FFmpeg from: https://ffmpeg.org/download.html#build-windows
2. Extract to a folder (e.g., `C:\ffmpeg`)
3. Add to PATH: Add `C:\ffmpeg\bin` to your system PATH
4. Restart your terminal/PowerShell

**Alternative (Windows with Chocolatey):**
```powershell
choco install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Linux:**
```bash
sudo apt install ffmpeg  # Ubuntu/Debian
sudo yum install ffmpeg  # CentOS/RHEL
```

### Step 2: Set Up API Keys

1. **OpenAI API Key** (for AI summaries):
   - Go to: https://platform.openai.com/api-keys
   - Create a new API key
   - Edit `.env` file and replace `your_openai_api_key_here` with your key

2. **Google Cloud Credentials** (for YouTube uploads):
   - Go to: https://console.cloud.google.com/
   - Create a new project
   - Enable YouTube Data API v3
   - Create OAuth 2.0 credentials
   - Download and save as `client_secrets.json` in the project folder

### Step 3: Test Everything

```bash
# Test your setup
python test_setup.py

# Test the app
python feedback_automation.py --help
```

### Step 4: Try with a Sample Video

1. **Record a short video** on your phone (30 seconds is fine)
2. **Transfer it to your computer** (USB, email, cloud storage)
3. **Run the app:**
   ```bash
   python feedback_automation.py --video "your_video.mp4" --company "Test Company"
   ```

## 📱 How to Use with Phone Videos

### Method 1: USB Transfer
1. Connect phone to computer via USB
2. Copy video files to your computer
3. Run the app on the computer

### Method 2: Cloud Storage
1. Upload video to Google Drive, Dropbox, etc.
2. Download to your computer
3. Run the app

### Method 3: Email
1. Email the video to yourself
2. Download attachment to computer
3. Run the app

## 🧪 Testing Without Real Video

If you don't have a video yet, you can test the setup:

```bash
# This will show you what the app would do
python feedback_automation.py --video "nonexistent.mp4" --company "Test"
```

## 📋 What the App Does

1. **Extracts audio** from your video using FFmpeg
2. **Generates AI summary** using OpenAI (if configured)
3. **Uploads to YouTube** with proper metadata
4. **Provides you with a YouTube link**

## 🔧 Troubleshooting

### "FFmpeg not found"
- Make sure FFmpeg is installed and in your PATH
- Restart your terminal after installation

### "Google credentials not found"
- Download `client_secrets.json` from Google Cloud Console
- Place it in the same folder as the script

### "OpenAI API key not configured"
- Get an API key from OpenAI
- Add it to the `.env` file

## 📞 Need Help?

1. Run `python test_setup.py` to see what's missing
2. Check the full README.md for detailed instructions
3. Make sure all dependencies are installed: `pip install -r requirements.txt`

## 🎯 Success Indicators

You'll know it's working when:
- ✅ `python test_setup.py` shows all green checkmarks
- ✅ `python feedback_automation.py --help` shows the help menu
- ✅ You can process a video and get a YouTube link 