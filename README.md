# Feedback Automation App

This application automates the process of processing feedback videos, generating AI summaries, and uploading them to YouTube.

## Features

- **Video Processing**: Extracts audio from video files using FFmpeg
- **AI Summarization**: Generates summaries of feedback content (currently dummy implementation)
- **YouTube Upload**: Automatically uploads processed videos to YouTube with proper metadata
- **Logging**: Comprehensive logging for debugging and monitoring

## Prerequisites

1. **Python 3.7+** installed on your system
2. **FFmpeg** installed and available in your system PATH
3. **Google Cloud Project** with YouTube Data API v3 enabled
4. **OpenAI API** account (for AI summarization)

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Install FFmpeg**:
   - **Windows**: Download from https://ffmpeg.org/download.html or use chocolatey: `choco install ffmpeg`
   - **macOS**: `brew install ffmpeg`
   - **Linux**: `sudo apt install ffmpeg` (Ubuntu/Debian) or `sudo yum install ffmpeg` (CentOS/RHEL)

4. **Set up Google Cloud credentials**:
   - Go to [Google Cloud Console](https://console.cloud.google.com/)
   - Create a new project or select existing one
   - Enable YouTube Data API v3
   - Create OAuth 2.0 credentials
   - Download the credentials file and save it as `client_secrets.json` in the project directory

5. **Set up OpenAI API** (optional, for AI summarization):
   - Get your API key from [OpenAI](https://platform.openai.com/)
   - Set environment variable: `export OPENAI_API_KEY="your-api-key"`

## Configuration

### Environment Variables

Create a `.env` file in the project directory:

```env
OPENAI_API_KEY=your_openai_api_key_here
YOUTUBE_CLIENT_SECRETS_FILE=client_secrets.json
```

### Google Cloud Setup

1. Download your OAuth 2.0 client secrets file from Google Cloud Console
2. Rename it to `client_secrets.json` and place it in the project directory
3. On first run, the app will open a browser window for authentication

## Usage

### Basic Usage

```bash
python feedback_automation.py --video path/to/your/video.mp4 --company "Company Name"
```

### Examples

```bash
# Process a feedback video for a specific company
python feedback_automation.py --video feedback_video.mp4 --company "Acme Corp"

# Process a screen recording
python feedback_automation.py --video screenshare.mp4 --company "Tech Startup"
```

### Command Line Arguments

- `--video`: Path to the video file (required)
- `--company`: Company name for tagging and summary generation (required)

## How It Works

1. **Video Processing**: The app extracts audio from the video file using FFmpeg
2. **AI Summarization**: Currently returns a dummy summary (ready for OpenAI integration)
3. **YouTube Upload**: Uploads the video to YouTube with:
   - Title: "Feedback for [Company] (AI Summarized)"
   - Description: Includes the AI summary
   - Tags: Company name, feedback, AI, automation
   - Privacy: Set to "unlisted"

## File Structure

```
feedback-automation/
├── feedback_automation.py    # Main application script
├── requirements.txt          # Python dependencies
├── client_secrets.json       # Google OAuth credentials (you need to add this)
├── .env                      # Environment variables (you need to create this)
├── README.md                 # This file
└── audio.wav                 # Generated audio file (temporary)
```

## Troubleshooting

### Common Issues

1. **FFmpeg not found**: Make sure FFmpeg is installed and in your system PATH
2. **Google authentication fails**: Ensure `client_secrets.json` is in the project directory
3. **YouTube upload fails**: Check your internet connection and Google Cloud API quotas
4. **Audio extraction fails**: Verify the video file is valid and accessible

### Logs

The application logs all activities to the console. Check the output for detailed error messages and progress updates.

## Customization

### Adding Real AI Summarization

Replace the dummy `summarize_video` function with actual OpenAI API calls:

```python
def summarize_video(video_path, company_name):
    # Extract audio
    audio_path = "audio.wav"
    extract_audio(video_path, audio_path)
    
    # Transcribe audio using OpenAI Whisper
    # Generate summary using OpenAI GPT
    # Return the summary
```

### Modifying YouTube Upload Settings

Edit the `upload_to_youtube` function to customize:
- Video privacy settings
- Default tags
- Description format
- Thumbnail settings

## Security Notes

- Keep your `client_secrets.json` file secure and never commit it to version control
- Use environment variables for API keys
- The `token.pickle` file contains sensitive authentication data

## License

This project is for educational and personal use. Please respect YouTube's terms of service and API usage limits. 