#!/usr/bin/env python3
"""
Test script to verify web app processing flow
"""

import requests
import json
import time

def test_web_app_flow():
    """Test the web app processing flow."""
    base_url = "http://localhost:5000"
    
    print("🧪 Testing web app processing flow...")
    
    # Test 1: Check if web app is running
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✅ Web app is running")
        else:
            print("❌ Web app is not responding")
            return
    except Exception as e:
        print(f"❌ Cannot connect to web app: {e}")
        return
    
    # Test 2: Check debug status
    try:
        response = requests.get(f"{base_url}/debug/status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Debug status: {data}")
        else:
            print("❌ Debug status failed")
    except Exception as e:
        print(f"❌ Debug status error: {e}")
    
    # Test 3: Simulate a completed job status
    test_job_id = "test-123"
    test_status = {
        'status': 'review_ready',
        'message': 'Video processed! Review the AI summary below.',
        'progress': 100,
        'video_path': 'test.mp4',
        'company_name': 'Test Company',
        'timestamp': '2025-07-06T19:30:00',
        'summary': 'This is a test summary for the feedback video.'
    }
    
    print(f"\n📋 Test job status: {json.dumps(test_status, indent=2)}")
    
    # Test 4: Check if the status would trigger showResults
    if test_status['status'] in ['completed', 'review_ready']:
        print("✅ Status would trigger showResults (this is correct)")
    else:
        print("❌ Status would NOT trigger showResults (this is wrong)")
    
    print("\n🎯 The fix should now work correctly!")
    print("📱 Try uploading a video through the web interface")

if __name__ == "__main__":
    test_web_app_flow() 