"""
Object detection system for monitoring items on the designated table
"""
import cv2
import numpy as np
from ultralytics import YOLO
from typing import List, Dict, Tuple, Optional
import config
import time

class ObjectDetector:
    def __init__(self, model_path: str = None):
        self.model_path = model_path or config.MODEL_CONFIG['model_path']
        self.model = None
        self.table_region = config.TABLE_CONFIG['table_region']
        self.confidence_threshold = config.MODEL_CONFIG['confidence_threshold']
        self.min_object_size = config.TABLE_CONFIG['min_object_size']
        self.detected_objects = []
        self.object_history = []
        self.load_model()
    
    def load_model(self):
        """Load the YOLO model"""
        try:
            self.model = YOLO(self.model_path)
            print(f"YOLO model loaded successfully from {self.model_path}")
        except Exception as e:
            print(f"Error loading YOLO model: {e}")
            self.model = None
    
    def detect_objects(self, frame: np.ndarray) -> List[Dict]:
        """Detect objects in the frame within the table region"""
        if self.model is None:
            return []
        
        # Extract table region from frame
        table_frame = self.extract_table_region(frame)
        
        # Run YOLO detection
        results = self.model(table_frame, conf=self.confidence_threshold)
        
        detected_objects = []
        for result in results:
            boxes = result.boxes
            if boxes is not None:
                for box in boxes:
                    # Get bounding box coordinates
                    x1, y1, x2, y2 = box.xyxy[0].cpu().numpy()
                    confidence = box.conf[0].cpu().numpy()
                    class_id = int(box.cls[0].cpu().numpy())
                    class_name = self.model.names[class_id]
                    
                    # Convert coordinates back to full frame coordinates
                    full_x1 = x1 + self.table_region['x']
                    full_y1 = y1 + self.table_region['y']
                    full_x2 = x2 + self.table_region['x']
                    full_y2 = y2 + self.table_region['y']
                    
                    # Check if object meets minimum size requirement
                    width = full_x2 - full_x1
                    height = full_y2 - full_y1
                    if width >= self.min_object_size and height >= self.min_object_size:
                        obj_info = {
                            'bbox': [full_x1, full_y1, full_x2, full_y2],
                            'confidence': float(confidence),
                            'class_id': class_id,
                            'class_name': class_name,
                            'timestamp': time.time(),
                            'area': width * height
                        }
                        detected_objects.append(obj_info)
        
        return detected_objects
    
    def extract_table_region(self, frame: np.ndarray) -> np.ndarray:
        """Extract the table region from the frame"""
        x = self.table_region['x']
        y = self.table_region['y']
        w = self.table_region['width']
        h = self.table_region['height']
        
        # Ensure coordinates are within frame bounds
        x = max(0, min(x, frame.shape[1] - w))
        y = max(0, min(y, frame.shape[0] - h))
        
        return frame[y:y+h, x:x+w]
    
    def track_objects(self, current_objects: List[Dict]) -> Dict:
        """Track objects and detect changes"""
        current_time = time.time()
        
        # Update object history
        self.object_history.append({
            'timestamp': current_time,
            'objects': current_objects.copy()
        })
        
        # Keep only recent history (last 5 seconds)
        cutoff_time = current_time - 5.0
        self.object_history = [entry for entry in self.object_history 
                             if entry['timestamp'] > cutoff_time]
        
        # Analyze changes
        changes = self.analyze_object_changes()
        
        return {
            'current_objects': current_objects,
            'object_count': len(current_objects),
            'changes': changes,
            'timestamp': current_time
        }
    
    def analyze_object_changes(self) -> Dict:
        """Analyze changes in detected objects"""
        if len(self.object_history) < 2:
            return {'objects_added': [], 'objects_removed': [], 'objects_moved': []}
        
        current_objects = self.object_history[-1]['objects']
        previous_objects = self.object_history[-2]['objects']
        
        # Simple change detection based on object count and positions
        current_count = len(current_objects)
        previous_count = len(previous_objects)
        
        objects_added = []
        objects_removed = []
        
        if current_count > previous_count:
            # Objects were added
            objects_added = current_objects[previous_count:]
        elif current_count < previous_count:
            # Objects were removed
            objects_removed = previous_objects[current_count:]
        
        return {
            'objects_added': objects_added,
            'objects_removed': objects_removed,
            'objects_moved': []  # Could implement more sophisticated tracking
        }
    
    def draw_detections(self, frame: np.ndarray, detections: List[Dict]) -> np.ndarray:
        """Draw detection results on the frame"""
        frame_copy = frame.copy()
        
        # Draw table region
        cv2.rectangle(frame_copy, 
                     (self.table_region['x'], self.table_region['y']),
                      (self.table_region['x'] + self.table_region['width'],
                       self.table_region['y'] + self.table_region['height'])),
                     (0, 255, 0), 2)
        
        # Draw detected objects
        for obj in detections:
            x1, y1, x2, y2 = map(int, obj['bbox'])
            confidence = obj['confidence']
            class_name = obj['class_name']
            
            # Draw bounding box
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), (255, 0, 0), 2)
            
            # Draw label
            label = f"{class_name}: {confidence:.2f}"
            label_size = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 2)[0]
            cv2.rectangle(frame_copy, (x1, y1 - label_size[1] - 10),
                         (x1 + label_size[0], y1), (255, 0, 0), -1)
            cv2.putText(frame_copy, label, (x1, y1 - 5),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 2)
        
        return frame_copy
    
    def get_object_statistics(self) -> Dict:
        """Get statistics about detected objects"""
        if not self.object_history:
            return {}
        
        total_objects = sum(len(entry['objects']) for entry in self.object_history)
        avg_objects = total_objects / len(self.object_history) if self.object_history else 0
        
        # Count objects by class
        class_counts = {}
        for entry in self.object_history:
            for obj in entry['objects']:
                class_name = obj['class_name']
                class_counts[class_name] = class_counts.get(class_name, 0) + 1
        
        return {
            'total_detections': total_objects,
            'average_objects': avg_objects,
            'class_distribution': class_counts,
            'history_length': len(self.object_history)
        }
    
    def is_item_on_table(self, frame: np.ndarray) -> Tuple[bool, List[Dict]]:
        """Check if any items are currently on the table"""
        detections = self.detect_objects(frame)
        return len(detections) > 0, detections
