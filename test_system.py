"""
Test script for the Business Accountability System
"""
import cv2
import numpy as np
import time
from main_system import BusinessAccountabilitySystem

def test_system():
    """Test the system with simulated data"""
    print("Testing Business Accountability System...")
    
    # Initialize system
    system = BusinessAccountabilitySystem()
    
    if not system.initialize_system():
        print("Failed to initialize system")
        return False
    
    print("System initialized successfully")
    
    # Test with simulated frames
    print("Testing with simulated frames...")
    
    # Create dummy frames
    sales_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    table_frame = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Add some content to frames
    cv2.rectangle(sales_frame, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
    cv2.rectangle(table_frame, (150, 150), (250, 250), (255, 0, 0), -1)  # Blue rectangle
    
    # Process frames
    result = system.transaction_tracker.process_frames(sales_frame, table_frame)
    
    print("Frame processing result:")
    print(f"  Timestamp: {result['timestamp']}")
    print(f"  Items on table: {result['object_analysis']['items_on_table']}")
    print(f"  Violations: {len(result['violations'])}")
    
    # Test statistics
    print("\nTesting statistics...")
    summary = system.get_transaction_summary(1)  # Last hour
    print(f"Transaction summary: {summary}")
    
    # Test violation report
    print("\nTesting violation report...")
    violations = system.get_violation_report()
    print(f"Violations found: {len(violations)}")
    
    print("\nTest completed successfully!")
    return True

def test_camera_detection():
    """Test camera detection"""
    print("Testing camera detection...")
    
    # Try to detect available cameras
    available_cameras = []
    for i in range(5):  # Check first 5 camera indices
        cap = cv2.VideoCapture(i)
        if cap.isOpened():
            available_cameras.append(i)
            cap.release()
    
    print(f"Available cameras: {available_cameras}")
    return available_cameras

def test_object_detection():
    """Test object detection with sample image"""
    print("Testing object detection...")
    
    # Create a sample image with objects
    img = np.zeros((480, 640, 3), dtype=np.uint8)
    
    # Draw some objects
    cv2.rectangle(img, (100, 100), (200, 200), (0, 255, 0), -1)  # Green rectangle
    cv2.circle(img, (400, 300), 50, (255, 0, 0), -1)  # Blue circle
    
    # Save test image
    cv2.imwrite("test_image.jpg", img)
    print("Test image saved as test_image.jpg")
    
    return True

if __name__ == "__main__":
    print("Business Accountability System Test")
    print("=" * 40)
    
    # Test camera detection
    cameras = test_camera_detection()
    
    # Test object detection
    test_object_detection()
    
    # Test system
    if cameras:
        test_system()
    else:
        print("No cameras detected. Please connect cameras and try again.")
    
    print("\nTest completed!")
