#!/usr/bin/env python3
"""
Test script for Feedback Automation App setup
"""

import os
import sys
import subprocess
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

def test_python_imports():
    """Test if all required Python packages can be imported."""
    print("🧪 Testing Python imports...")
    
    required_packages = [
        'openai',
        'googleapiclient',
        'google_auth_oauthlib',
        'google.auth',
        'dotenv'
    ]
    
    failed_imports = []
    
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package}")
            failed_imports.append(package)
    
    if failed_imports:
        print(f"\n❌ Failed to import: {', '.join(failed_imports)}")
        print("Run: pip install -r requirements.txt")
        return False
    
    print("✅ All Python packages imported successfully")
    return True

def test_ffmpeg():
    """Test if FFmpeg is working."""
    print("\n🎬 Testing FFmpeg...")
    
    try:
        result = subprocess.run(
            ["ffmpeg", "-version"], 
            capture_output=True, 
            text=True, 
            check=True
        )
        version_line = result.stdout.split('\n')[0]
        print(f"  ✅ FFmpeg: {version_line}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("  ❌ FFmpeg not found or not working")
        return False

def test_env_file():
    """Test if .env file exists and has required variables."""
    print("\n📝 Testing .env file...")
    
    env_file = Path(".env")
    if not env_file.exists():
        print("  ❌ .env file not found")
        return False
    
    print("  ✅ .env file exists")
    
    # Check for required variables
    required_vars = ['OPENAI_API_KEY']
    missing_vars = []
    
    for var in required_vars:
        if not os.getenv(var):
            missing_vars.append(var)
    
    if missing_vars:
        print(f"  ⚠️  Missing environment variables: {', '.join(missing_vars)}")
        print("  💡 Edit .env file to add missing variables")
        return False
    
    print("  ✅ All required environment variables found")
    return True

def test_google_credentials():
    """Test if Google credentials file exists."""
    print("\n🔐 Testing Google credentials...")
    
    creds_file = Path("client_secrets.json")
    if not creds_file.exists():
        print("  ❌ client_secrets.json not found")
        print("  💡 Download from Google Cloud Console")
        return False
    
    print("  ✅ Google credentials file found")
    return True

def test_openai_api():
    """Test OpenAI API connection."""
    print("\n🤖 Testing OpenAI API...")
    
    api_key = os.getenv('OPENAI_API_KEY')
    if not api_key or api_key == 'your_openai_api_key_here':
        print("  ⚠️  OpenAI API key not configured")
        return False
    
    try:
        from openai import OpenAI
        client = OpenAI(api_key=api_key)
        
        # Test with a simple API call
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": "Hello"}],
            max_tokens=5
        )
        print("  ✅ OpenAI API connection successful")
        return True
    except Exception as e:
        print(f"  ❌ OpenAI API test failed: {e}")
        return False

def test_video_processing():
    """Test video processing capabilities."""
    print("\n🎥 Testing video processing...")
    
    # Check if we can import the main module
    try:
        from feedback_automation import FeedbackAutomation
        automation = FeedbackAutomation()
        print("  ✅ FeedbackAutomation class initialized")
        return True
    except Exception as e:
        print(f"  ❌ Video processing test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Testing Feedback Automation App Setup\n")
    
    tests = [
        ("Python Imports", test_python_imports),
        ("FFmpeg", test_ffmpeg),
        ("Environment File", test_env_file),
        ("Google Credentials", test_google_credentials),
        ("OpenAI API", test_openai_api),
        ("Video Processing", test_video_processing)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"  ❌ {test_name} test failed with error: {e}")
            results.append((test_name, False))
    
    print("\n" + "="*50)
    print("📋 Test Results:")
    
    passed = 0
    for test_name, result in results:
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"  {test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 {passed}/{len(results)} tests passed")
    
    if passed == len(results):
        print("\n🎉 All tests passed! Your setup is ready to use.")
        print("\n📖 Try running:")
        print("  python feedback_automation.py --help")
    else:
        print("\n⚠️  Some tests failed. Please fix the issues before using the app.")
        print("\n💡 Run the setup script for help:")
        print("  python setup.py")

if __name__ == "__main__":
    main() 