#!/usr/bin/env python3
import subprocess
import sys
import time
import webbrowser

def launch_app(app_name):
    """Launch a specific application."""
    apps = {
        'feedback': {
            'file': 'feedback_web_app.py',
            'port': 5001,
            'url': 'http://localhost:5001'
        },
        'bid4assets': {
            'file': 'bid4assets_web_app.py',
            'port': 5002,
            'url': 'http://localhost:5002'
        }
    }
    
    if app_name not in apps:
        print(f"Unknown app: {app_name}")
        print(f"Available apps: {', '.join(apps.keys())}")
        return
    
    app_info = apps[app_name]
    print(f"Launching {app_name} on port {app_info['port']}...")
    
    # Start the Flask app
    process = subprocess.Popen([sys.executable, app_info['file']])
    
    # Wait a moment for the server to start
    time.sleep(2)
    
    # Open browser
    webbrowser.open(app_info['url'])
    
    try:
        process.wait()
    except KeyboardInterrupt:
        print(f"\nShutting down {app_name}...")
        process.terminate()

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python app_launcher.py <app_name>")
        print("Available apps: feedback, bid4assets")
        sys.exit(1)
    
    launch_app(sys.argv[1]) 