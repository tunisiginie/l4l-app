#!/usr/bin/env python3
"""
Test script to check video processing functionality
"""

import os
import sys
from dotenv import load_dotenv
from feedback_automation import FeedbackAutomation

# Load environment variables
load_dotenv()

def test_automation():
    """Test the automation class."""
    print("🧪 Testing FeedbackAutomation class...")
    
    try:
        # Initialize automation
        automation = FeedbackAutomation()
        print("✅ Automation initialized successfully")
        
        # Check if we have a test video file
        test_video = None
        for file in os.listdir('uploads'):
            if file.endswith(('.mp4', '.mov', '.avi', '.mkv')):
                test_video = os.path.join('uploads', file)
                break
        
        if test_video:
            print(f"📹 Found test video: {test_video}")
            
            # Test processing
            print("🔄 Testing video processing...")
            success = automation.process_video(test_video, "Test Company")
            
            if success:
                summary = automation.get_last_summary()
                print(f"✅ Processing successful!")
                print(f"📝 Summary: {summary}")
            else:
                print("❌ Processing failed")
        else:
            print("⚠️  No test video found in uploads folder")
            
    except Exception as e:
        print(f"❌ Error testing automation: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_automation() 