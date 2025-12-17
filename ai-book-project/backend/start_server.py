#!/usr/bin/env python
"""
Script to start the RAG chatbot API server
"""
import subprocess
import sys
import os

def start_server():
    """Start the FastAPI server using uvicorn"""
    print("Starting AI Book RAG Chatbot API server...")
    print("Server will be available at: http://localhost:8000")
    print("Press Ctrl+C to stop the server\n")
    
    try:
        # Run uvicorn to start the server
        result = subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "main:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error starting server: {e}")
        sys.exit(1)
    except KeyboardInterrupt:
        print("\nServer stopped by user.")
        sys.exit(0)

if __name__ == "__main__":
    start_server()