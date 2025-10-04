"""
Setup script for Business Accountability System
"""
import os
import sys
import subprocess
import platform

def install_requirements():
    """Install required packages"""
    print("Installing required packages...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Requirements installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Error installing requirements: {e}")
        return False

def create_directories():
    """Create necessary directories"""
    directories = ['models', 'data', 'logs', 'exports', 'debug']
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")

def check_cameras():
    """Check for available cameras"""
    print("Checking for available cameras...")
    try:
        import cv2
        available_cameras = []
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                available_cameras.append(i)
                cap.release()
        
        if available_cameras:
            print(f"Found cameras at indices: {available_cameras}")
            return available_cameras
        else:
            print("No cameras detected. Please connect cameras.")
            return []
    except ImportError:
        print("OpenCV not installed. Please install requirements first.")
        return []

def main():
    print("Business Accountability System Setup")
    print("=" * 40)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("Error: Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"Python version: {sys.version}")
    print(f"Platform: {platform.system()} {platform.release()}")
    
    # Install requirements
    if not install_requirements():
        print("Failed to install requirements")
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    # Check cameras
    cameras = check_cameras()
    
    print("\nSetup completed!")
    print("\nTo run the system:")
    print("  python run_system.py --mode gui")
    print("  python run_system.py --mode test")
    print("  python run_system.py --mode headless")
    
    if cameras:
        print(f"\nDetected cameras: {cameras}")
        print("You can configure camera IDs in the GUI settings")
    else:
        print("\nNo cameras detected. Please connect cameras and run:")
        print("  python run_system.py --mode test")

if __name__ == "__main__":
    main()
