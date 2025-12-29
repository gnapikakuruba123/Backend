#!/usr/bin/env python3
"""
Smart LMS Demo Script
Run this to start the web application
"""

import uvicorn
import webbrowser
import time
import threading

def open_browser():
    """Open browser after a short delay"""
    time.sleep(2)
    webbrowser.open('http://127.0.0.1:8000')

def main():
    print("🚀 Starting Smart Learning Management System")
    print("=" * 50)
    print("📚 Features:")
    print("  • Upload PDF/Image files")
    print("  • AI-powered content summarization")
    print("  • Interactive Q&A with AI tutor")
    print("  • Automatic quiz generation")
    print("  • Performance analysis")
    print("  • Personalized learning resources")
    print("=" * 50)
    print("🌐 Opening web interface at: http://127.0.0.1:8000")
    print("⚠️  Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start browser in a separate thread
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    # Start the server
    uvicorn.run(
        "main:app",
        host="127.0.0.1",
        port=8000,
        reload=True,
        log_level="info"
    )

if __name__ == "__main__":
    main()