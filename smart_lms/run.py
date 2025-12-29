#!/usr/bin/env python3
"""
Smart LMS Backend Startup Script
Run this to start the FastAPI server
"""

import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )