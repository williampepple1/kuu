"""
Main system that integrates all components for business accountability
"""
import cv2
import numpy as np
import time
import threading
from typing import Dict, Optional
import config
from camera_manager import CameraManager
from transaction_tracker import TransactionTracker
from object_detector import ObjectDetector
from behavior_analyzer import BehaviorAnalyzer

class BusinessAccountabilitySystem:
    def __init__(self):
        self.camera_manager = CameraManager()
        self.transaction_tracker = TransactionTracker()
        self.object_detector = ObjectDetector()
        self.behavior_analyzer = BehaviorAnalyzer()
        
        self.running = False
        self.processing_thread = None
        
        # Frame storage
        self.sales_person_frame = None
        self.table_frame = None
        self.frame_lock = threading.Lock()
        
        # Statistics
        self.session_stats = {
            'start_time': None,
            'total_frames_processed': 0,
            'violations_detected': 0,
            'transactions_processed': 0
        }
    
    def initialize_system(self) -> bool:
        """Initialize the entire system"""
        print("Initializing Business Accountability System...")
        
        # Initialize cameras
        sales_camera_ok = self.camera_manager.initialize_camera(
            config.CAMERA_CONFIG['sales_person_camera']['id'],
            'sales_person',
            config.CAMERA_CONFIG['sales_person_camera']['resolution']
        )
        
        table_camera_ok = self.camera_manager.initialize_camera(
            config.CAMERA_CONFIG['table_camera']['id'],
            'table',
            config.CAMERA_CONFIG['table_camera']['resolution']
        )
        
        if not sales_camera_ok or not table_camera_ok:
            print("Failed to initialize cameras")
            return False
        
        # Register alert callback
        self.transaction_tracker.register_alert_callback(self._handle_alert)
        
        print("System initialized successfully")
        return True
    
    def start_system(self):
        """Start the entire system"""
        if self.running:
            print("System is already running")
            return
        
        print("Starting Business Accountability System...")
        
        # Start camera feeds
        self.camera_manager.start_camera_feed('sales_person', self._sales_person_callback)
        self.camera_manager.start_camera_feed('table', self._table_callback)
        
        # Start transaction tracking
        self.transaction_tracker.start_tracking()
        
        # Start main processing loop
        self.running = True
        self.processing_thread = threading.Thread(target=self._processing_loop, daemon=True)
        self.processing_thread.start()
        
        self.session_stats['start_time'] = time.time()
        print("System started successfully")
    
    def stop_system(self):
        """Stop the entire system"""
        if not self.running:
            print("System is not running")
            return
        
        print("Stopping Business Accountability System...")
        
        self.running = False
        
        # Stop processing thread
        if self.processing_thread:
            self.processing_thread.join(timeout=2)
        
        # Stop transaction tracking
        self.transaction_tracker.stop_tracking()
        
        # Stop camera feeds
        self.camera_manager.stop_all_cameras()
        
        # Release cameras
        self.camera_manager.release_all_cameras()
        
        print("System stopped")
    
    def _sales_person_callback(self, frame, camera_name):
        """Callback for sales person camera"""
        with self.frame_lock:
            self.sales_person_frame = frame.copy()
    
    def _table_callback(self, frame, camera_name):
        """Callback for table camera"""
        with self.frame_lock:
            self.table_frame = frame.copy()
    
    def _processing_loop(self):
        """Main processing loop"""
        while self.running:
            try:
                with self.frame_lock:
                    sales_frame = self.sales_person_frame
                    table_frame = self.table_frame
                
                if sales_frame is not None and table_frame is not None:
                    # Process frames
                    result = self.transaction_tracker.process_frames(sales_frame, table_frame)
                    
                    # Update statistics
                    self.session_stats['total_frames_processed'] += 1
                    if result['violations']:
                        self.session_stats['violations_detected'] += len(result['violations'])
                    self.session_stats['transactions_processed'] += 1
                    
                    # Optional: Save frames with annotations for debugging
                    if config.LOGGING_CONFIG['log_level'] == 'DEBUG':
                        self._save_debug_frames(sales_frame, table_frame, result)
                
                time.sleep(0.1)  # 10 FPS processing
                
            except Exception as e:
                print(f"Error in processing loop: {e}")
                time.sleep(1)
    
    def _handle_alert(self, alert_data):
        """Handle alert notifications"""
        print(f"ALERT: {alert_data['message']}")
        print(f"Violation count: {alert_data['violation_count']}")
        
        # Here you could add more alert handling like:
        # - Send email notifications
        # - Save alert images
        # - Trigger external systems
    
    def _save_debug_frames(self, sales_frame, table_frame, result):
        """Save frames with annotations for debugging"""
        try:
            timestamp = int(time.time())
            
            # Draw annotations on frames
            sales_annotated = self.behavior_analyzer.draw_analysis(sales_frame, result['behavior_analysis'])
            table_annotated = self.object_detector.draw_detections(table_frame, result['object_analysis']['detections'])
            
            # Save frames
            cv2.imwrite(f"debug/sales_{timestamp}.jpg", sales_annotated)
            cv2.imwrite(f"debug/table_{timestamp}.jpg", table_annotated)
            
        except Exception as e:
            print(f"Error saving debug frames: {e}")
    
    def get_system_status(self) -> Dict:
        """Get current system status"""
        return {
            'running': self.running,
            'session_stats': self.session_stats,
            'camera_status': {
                'sales_person': self.camera_manager.get_camera_info('sales_person'),
                'table': self.camera_manager.get_camera_info('table')
            },
            'transaction_status': self.transaction_tracker.get_current_status()
        }
    
    def get_live_feed(self, camera_name: str) -> Optional[np.ndarray]:
        """Get live feed from a specific camera"""
        return self.camera_manager.get_latest_frame(camera_name)
    
    def get_transaction_summary(self, hours: int = 24) -> Dict:
        """Get transaction summary"""
        return self.transaction_tracker.get_transaction_summary(hours)
    
    def get_violation_report(self, start_date: str = None, end_date: str = None) -> list:
        """Get violation report"""
        return self.transaction_tracker.get_violation_report(start_date, end_date)
    
    def reset_violation_count(self):
        """Reset violation count"""
        self.transaction_tracker.reset_violation_count()
    
    def configure_table_region(self, x: int, y: int, width: int, height: int):
        """Configure the table region for object detection"""
        config.TABLE_CONFIG['table_region'] = {
            'x': x, 'y': y, 'width': width, 'height': height
        }
        print(f"Table region configured: ({x}, {y}, {width}, {height})")
    
    def __del__(self):
        """Cleanup when object is destroyed"""
        self.stop_system()
