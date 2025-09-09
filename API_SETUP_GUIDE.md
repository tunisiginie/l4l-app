# API Setup Guide - Step by Step

## 🔑 OpenAI API Key Setup

### Step 1: Get Your OpenAI API Key

1. **Go to OpenAI**: https://platform.openai.com/api-keys
2. **Sign up or log in** (free account is fine)
3. **Click "Create new secret key"**
4. **Give it a name** (e.g., "Feedback Automation")
5. **Copy the key** (starts with `sk-`)
6. **Keep it safe** - you won't see it again!

### Step 2: Add to Your .env File

1. **Open your `.env` file** in Notepad
2. **Find this line**: `OPENAI_API_KEY=your_openai_api_key_here`
3. **Replace** `your_openai_api_key_here` with your actual key
4. **Save the file**

**Example:**
```env
OPENAI_API_KEY=sk-1234567890abcdef1234567890abcdef1234567890abcdef
```

---

## 🔐 Google Cloud Credentials Setup

### Step 1: Create Google Cloud Project

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Click "Select a project"** at the top
3. **Click "New Project"**
4. **Enter project name**: "Feedback Automation" (or any name)
5. **Click "Create"**
6. **Wait for project to be created**

### Step 2: Enable YouTube Data API

1. **In your new project**, go to the **Navigation Menu** (☰)
2. **Click "APIs & Services"** → **"Library"**
3. **Search for "YouTube Data API v3"**
4. **Click on it** and then **"Enable"**

### Step 3: Create OAuth 2.0 Credentials

1. **Go to "APIs & Services"** → **"Credentials"**
2. **Click "Create Credentials"** → **"OAuth client ID"**
3. **If prompted**, click **"Configure Consent Screen"**
   - **User Type**: External
   - **App name**: "Feedback Automation"
   - **User support email**: Your email
   - **Developer contact email**: Your email
   - **Click "Save and Continue"** through the rest
4. **Back to "Create OAuth client ID"**
   - **Application type**: Desktop application
   - **Name**: "Feedback Automation Desktop"
   - **Click "Create"**

### Step 4: Download Credentials

1. **Click "Download"** (JSON button)
2. **Save the file** as `client_secrets.json` in your project folder
3. **Make sure it's in the same folder** as `feedback_automation.py`

---

## 🧪 Test Your Setup

After setting up both keys:

```bash
# Test everything
python test_setup.py

# Should show all green checkmarks!
```

---

## 💰 Cost Information

### OpenAI API:
- **Free tier**: $5 credit (usually enough for testing)
- **Paid**: ~$0.006 per 1K tokens (very cheap for summaries)
- **You can set spending limits** in your OpenAI account

### Google Cloud:
- **YouTube Data API**: Free tier includes 10,000 units/day
- **Each video upload**: ~1,600 units
- **You can upload ~6 videos per day for free**

---

## 🔧 Troubleshooting

### "OpenAI API key not configured"
- Make sure you replaced `your_openai_api_key_here` in `.env`
- Check that the key starts with `sk-`
- Restart your terminal after editing `.env`

### "Google credentials not found"
- Make sure `client_secrets.json` is in the same folder as your script
- Check that you downloaded the JSON file (not just the key)
- Verify the file name is exactly `client_secrets.json`

### "API quota exceeded"
- Check your OpenAI account for remaining credits
- Check Google Cloud Console for API quotas
- You can set up billing alerts to avoid surprises

---

## 🎯 Success Indicators

You'll know everything is working when:
- ✅ `python test_setup.py` shows all green checkmarks
- ✅ You can process a video and get an AI summary
- ✅ Videos upload to YouTube successfully
- ✅ You get a YouTube link after processing

---

## 📞 Need Help?

1. **Check the error messages** in the terminal
2. **Verify your API keys** are correct
3. **Make sure files are in the right locations**
4. **Restart your terminal** after making changes 