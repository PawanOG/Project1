#!/usr/bin/env python
import sys
import os

# Add the KrishiMitra.py directory to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Now run uvicorn
from uvicorn import run

if __name__ == "__main__":
    run(
        "backend.main:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )
