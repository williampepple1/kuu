"""
Camera management system for multiple camera feeds
"""
import cv2
import threading
import queue
import time
from typing import Optional, Tuple, Callable
import config

class CameraManager:
    def __init__(self):
        self.cameras = {}
        self.camera_threads = {}
        self.frame_queues = {}
        self.running = False
        
    def initialize_camera(self, camera_id: int, camera_name: str, 
                         resolution: Tuple[int, int] = (640, 480)) -> bool:
        """Initialize a camera with given parameters"""
        try:
            cap = cv2.VideoCapture(camera_id)
            if not cap.isOpened():
                print(f"Failed to open camera {camera_id}")
                return False
            
            # Set camera properties
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, resolution[0])
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, resolution[1])
            cap.set(cv2.CAP_PROP_FPS, 30)
            
            self.cameras[camera_name] = cap
            self.frame_queues[camera_name] = queue.Queue(maxsize=10)
            
            print(f"Camera {camera_name} initialized successfully")
            return True
            
        except Exception as e:
            print(f"Error initializing camera {camera_id}: {e}")
            return False
    
    def start_camera_feed(self, camera_name: str, callback: Callable = None):
        """Start camera feed in a separate thread"""
        if camera_name not in self.cameras:
            print(f"Camera {camera_name} not initialized")
            return False
        
        def camera_loop():
            cap = self.cameras[camera_name]
            frame_queue = self.frame_queues[camera_name]
            
            while self.running:
                ret, frame = cap.read()
                if ret:
                    # Add frame to queue
                    if not frame_queue.full():
                        frame_queue.put(frame.copy())
                    
                    # Call callback if provided
                    if callback:
                        callback(frame, camera_name)
                else:
                    print(f"Failed to read frame from camera {camera_name}")
                    time.sleep(0.1)
        
        self.running = True
        thread = threading.Thread(target=camera_loop, daemon=True)
        self.camera_threads[camera_name] = thread
        thread.start()
        
        return True
    
    def get_latest_frame(self, camera_name: str) -> Optional[any]:
        """Get the latest frame from a camera"""
        if camera_name not in self.frame_queues:
            return None
        
        frame_queue = self.frame_queues[camera_name]
        try:
            # Get the latest frame, discarding older ones
            frame = frame_queue.get_nowait()
            while not frame_queue.empty():
                frame = frame_queue.get_nowait()
            return frame
        except queue.Empty:
            return None
    
    def stop_camera_feed(self, camera_name: str):
        """Stop a specific camera feed"""
        if camera_name in self.camera_threads:
            self.camera_threads[camera_name].join(timeout=1)
            del self.camera_threads[camera_name]
    
    def stop_all_cameras(self):
        """Stop all camera feeds"""
        self.running = False
        for camera_name in list(self.camera_threads.keys()):
            self.stop_camera_feed(camera_name)
    
    def release_camera(self, camera_name: str):
        """Release camera resources"""
        if camera_name in self.cameras:
            self.cameras[camera_name].release()
            del self.cameras[camera_name]
        
        if camera_name in self.frame_queues:
            del self.frame_queues[camera_name]
    
    def release_all_cameras(self):
        """Release all camera resources"""
        for camera_name in list(self.cameras.keys()):
            self.release_camera(camera_name)
    
    def get_camera_info(self, camera_name: str) -> dict:
        """Get camera information"""
        if camera_name not in self.cameras:
            return {}
        
        cap = self.cameras[camera_name]
        return {
            'width': int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)),
            'height': int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT)),
            'fps': cap.get(cv2.CAP_PROP_FPS),
            'is_opened': cap.isOpened()
        }
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop_all_cameras()
        self.release_all_cameras()
