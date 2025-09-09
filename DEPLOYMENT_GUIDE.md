# 🚀 Deployment Guide: Feedback Automation Web App

## Overview
This guide will help you deploy your feedback automation web app to Render.com so you can access it from your iPhone or any device via the internet.

## Prerequisites
- ✅ Your local setup is working (all tests pass)
- ✅ You have a GitHub account
- ✅ You have a Render.com account (free)

## Step 1: Prepare Your Code for Deployment

### 1.1 Update your .env file
Add a Flask secret key to your `.env` file:
```
FLASK_SECRET_KEY=your-super-secret-key-here-make-it-long-and-random
```

### 1.2 Create a .gitignore file (if not exists)
Make sure your `.gitignore` includes:
```
.env
uploads/
processed/
*.log
__pycache__/
*.pyc
token.pickle
```

### 1.3 Test locally
```bash
python web_app.py
```
Visit: http://localhost:5000

## Step 2: Deploy to Render

### 2.1 Push to GitHub
1. Create a new repository on GitHub
2. Push your code:
```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO_NAME.git
git push -u origin main
```

### 2.2 Deploy on Render
1. Go to [render.com](https://render.com) and sign up/login
2. Click "New +" → "Web Service"
3. Connect your GitHub repository
4. Configure the service:
   - **Name**: `feedback-automation`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn web_app:app`
   - **Plan**: Free (or paid if you need more resources)

### 2.3 Set Environment Variables
In Render dashboard, go to your service → Environment → Add Environment Variable:

| Key | Value |
|-----|-------|
| `FLASK_SECRET_KEY` | `your-super-secret-key-here` |
| `OPENAI_API_KEY` | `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` |
| `YOUTUBE_CLIENT_SECRETS_FILE` | `client_secrets.json` |
| `DEFAULT_VIDEO_PRIVACY` | `unlisted` |
| `DEFAULT_AUDIO_FORMAT` | `wav` |
| `DEFAULT_AUDIO_SAMPLE_RATE` | `16000` |
| `DEFAULT_AUDIO_CHANNELS` | `1` |
| `LOG_LEVEL` | `INFO` |
| `LOG_FILE` | `feedback_automation.log` |

### 2.4 Upload Google Credentials
1. In Render dashboard, go to your service → Files
2. Upload your `client_secrets.json` file to the root directory

## Step 3: Access from Your iPhone

### 3.1 Get Your App URL
After deployment, Render will give you a URL like:
`https://your-app-name.onrender.com`

### 3.2 Test on iPhone
1. Open Safari on your iPhone
2. Go to your app URL
3. Upload a video and test the functionality

## Step 4: Security Considerations

### 4.1 Add Basic Authentication (Optional)
For additional security, you can add a simple password protection:

```python
# Add to web_app.py
from functools import wraps
from flask import request, Response

def check_auth(username, password):
    return username == 'admin' and password == 'your-password'

def authenticate():
    return Response(
        'Could not verify your access level for that URL.\n'
        'You have to login with proper credentials', 401,
        {'WWW-Authenticate': 'Basic realm="Login Required"'})

def requires_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth = request.authorization
        if not auth or not check_auth(auth.username, auth.password):
            return authenticate()
        return f(*args, **kwargs)
    return decorated

# Add @requires_auth decorator to routes you want to protect
@app.route('/')
@requires_auth
def index():
    return render_template('index.html')
```

### 4.2 Custom Domain (Optional)
1. Buy a domain (e.g., from Namecheap, GoDaddy)
2. In Render, go to your service → Settings → Custom Domains
3. Add your domain and configure DNS

## Troubleshooting

### Common Issues:

1. **Build fails**: Check that all dependencies are in `requirements.txt`
2. **Environment variables not working**: Make sure they're set correctly in Render dashboard
3. **Google credentials not found**: Upload `client_secrets.json` to Render Files section
4. **App crashes**: Check Render logs for error messages

### Check Logs:
In Render dashboard → your service → Logs

## Usage

### From iPhone:
1. Open Safari
2. Go to your app URL
3. Enter company name
4. Tap "Choose File" to select a video
5. Tap "Process Video"
6. Wait for processing to complete

### Features:
- ✅ Mobile-friendly interface
- ✅ Drag & drop support (on desktop)
- ✅ Real-time progress updates
- ✅ Background processing
- ✅ YouTube upload integration
- ✅ AI-powered video summarization

## Cost
- **Render Free Tier**: $0/month (with limitations)
- **Render Paid**: $7/month for more resources
- **OpenAI API**: Pay per use (very cheap for small usage)
- **Domain**: ~$10-15/year (optional)

## Next Steps
1. Deploy and test
2. Add authentication if needed
3. Consider custom domain
4. Monitor usage and costs
5. Scale up if needed

---

**Your app will be accessible from anywhere in the world! 🌍** 