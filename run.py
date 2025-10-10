#!/usr/bin/env python
import subprocess
import sys
import os

def main():
    print("Initializing database with seed data...")
    subprocess.run(["uv", "run", "python", "-m", "backend.seed_data"], check=False)
    
    print("\nStarting FastAPI server...")
    subprocess.run([
        "uv", "run", "uvicorn",
        "backend.main:app",
        "--host", "0.0.0.0",
        "--port", "5000",
        "--reload"
    ])

if __name__ == "__main__":
    main()
