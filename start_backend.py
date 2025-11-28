#!/usr/bin/env python
"""
Backend startup script with proper module loading
"""
import sys
import os

# Add current directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    from backend.main import app
    
    print("🚀 Starting KrishiMitra Backend API Server...")
    print("📍 Backend running on: http://127.0.0.1:8000")
    
    uvicorn.run(
        app, 
        host="127.0.0.1", 
        port=8000,
        log_level="info"
    )
