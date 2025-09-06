#!/usr/bin/env python3
"""
Main entry point for the Healthcare Management Chatbot
"""

import os
import sys
import subprocess
from pathlib import Path

def check_python_version():
    """Check if Python version is compatible"""
    if sys.version_info < (3, 8):
        print("❌ Error: Python 3.8 or higher is required")
        print(f"Current version: {sys.version}")
        sys.exit(1)
    print(f"✅ Python version: {sys.version.split()[0]}")

def check_dependencies():
    """Check if required dependencies are installed"""
    required_packages = [
        'streamlit',
        'langchain',
        'chromadb',
        'sentence-transformers',
        'pandas',
        'numpy'
    ]
    
    missing_packages = []
    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print("❌ Missing required packages:")
        for package in missing_packages:
            print(f"   - {package}")
        print("\nPlease install dependencies with:")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    print("✅ All required dependencies are installed")

def create_directories():
    """Create necessary directories"""
    directories = ['data', 'vector_db', 'temp_uploads']
    
    for directory in directories:
        Path(directory).mkdir(exist_ok=True)
        print(f"✅ Directory created/verified: {directory}")

def check_environment():
    """Check environment configuration"""
    env_file = Path('.env')
    if not env_file.exists():
        print("⚠️  Warning: .env file not found")
        print("   The system will work with limited functionality")
        print("   For full features, create .env file with OPENAI_API_KEY")
    else:
        print("✅ Environment file found")

def main():
    """Main entry point"""
    print("🏥 Healthcare Management Chatbot - Starting...")
    print("=" * 50)
    
    # Pre-flight checks
    check_python_version()
    check_dependencies()
    create_directories()
    check_environment()
    
    print("\n🚀 Starting the application...")
    print("   The chatbot will open in your default web browser")
    print("   If it doesn't open automatically, go to: http://localhost:8501")
    print("\n" + "=" * 50)
    
    # Start Streamlit app
    try:
        subprocess.run([
            sys.executable, "-m", "streamlit", "run", "app.py",
            "--server.port", "8501",
            "--server.address", "localhost",
            "--browser.gatherUsageStats", "false"
        ])
    except KeyboardInterrupt:
        print("\n👋 Application stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting application: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
