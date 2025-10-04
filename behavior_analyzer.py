"""
Behavior analysis system for monitoring sales person activities
"""
import cv2
import numpy as np
from typing import Dict, List, Tuple, Optional
import time
from collections import deque
import config

class BehaviorAnalyzer:
    def __init__(self):
        self.motion_history = deque(maxlen=30)  # Keep last 30 frames
        self.activity_history = deque(maxlen=100)  # Keep last 100 activity records
        self.background_subtractor = cv2.createBackgroundSubtractorMOG2(
            detectShadows=True, varThreshold=50, history=500
        )
        self.last_activity_time = time.time()
        self.activity_threshold = 0.1  # Threshold for detecting activity
        self.motion_threshold = 1000  # Threshold for significant motion
        
    def analyze_frame(self, frame: np.ndarray) -> Dict:
        """Analyze sales person behavior in the frame"""
        current_time = time.time()
        
        # Detect motion
        motion_detected, motion_areas = self.detect_motion(frame)
        
        # Analyze activity level
        activity_level = self.calculate_activity_level(motion_areas)
        
        # Detect specific behaviors
        behaviors = self.detect_behaviors(frame, motion_areas)
        
        # Update history
        self.update_activity_history(activity_level, current_time)
        
        # Generate activity summary
        activity_summary = self.generate_activity_summary()
        
        return {
            'timestamp': current_time,
            'motion_detected': motion_detected,
            'activity_level': activity_level,
            'motion_areas': motion_areas,
            'behaviors': behaviors,
            'activity_summary': activity_summary
        }
    
    def detect_motion(self, frame: np.ndarray) -> Tuple[bool, List[Dict]]:
        """Detect motion in the frame using background subtraction"""
        # Apply background subtraction
        fg_mask = self.background_subtractor.apply(frame)
        
        # Apply morphological operations to reduce noise
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_OPEN, kernel)
        fg_mask = cv2.morphologyEx(fg_mask, cv2.MORPH_CLOSE, kernel)
        
        # Find contours of moving objects
        contours, _ = cv2.findContours(fg_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        motion_areas = []
        total_motion_area = 0
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if area > 500:  # Filter out small noise
                x, y, w, h = cv2.boundingRect(contour)
                motion_areas.append({
                    'bbox': [x, y, x + w, y + h],
                    'area': area,
                    'center': [x + w//2, y + h//2]
                })
                total_motion_area += area
        
        motion_detected = total_motion_area > self.motion_threshold
        
        return motion_detected, motion_areas
    
    def calculate_activity_level(self, motion_areas: List[Dict]) -> float:
        """Calculate the overall activity level"""
        if not motion_areas:
            return 0.0
        
        total_area = sum(area['area'] for area in motion_areas)
        frame_area = 640 * 480  # Assuming standard resolution
        activity_level = min(total_area / frame_area, 1.0)
        
        return activity_level
    
    def detect_behaviors(self, frame: np.ndarray, motion_areas: List[Dict]) -> Dict:
        """Detect specific behaviors based on motion patterns"""
        behaviors = {
            'standing': False,
            'moving': False,
            'hand_gestures': False,
            'interacting_with_customer': False,
            'handling_items': False
        }
        
        if not motion_areas:
            return behaviors
        
        # Analyze motion patterns
        total_motion_area = sum(area['area'] for area in motion_areas)
        
        # Standing detection (minimal motion)
        behaviors['standing'] = total_motion_area < self.motion_threshold * 0.3
        
        # Moving detection (significant motion)
        behaviors['moving'] = total_motion_area > self.motion_threshold * 0.7
        
        # Hand gestures detection (small, rapid movements)
        small_motions = [area for area in motion_areas if area['area'] < 2000]
        behaviors['hand_gestures'] = len(small_motions) > 2
        
        # Customer interaction detection (motion in specific areas)
        # This is a simplified version - in practice, you'd need more sophisticated analysis
        center_motions = [area for area in motion_areas 
                         if self.is_in_center_region(area['center'])]
        behaviors['interacting_with_customer'] = len(center_motions) > 0
        
        # Item handling detection (motion with specific patterns)
        behaviors['handling_items'] = (total_motion_area > self.motion_threshold * 0.5 and 
                                                   len(motion_areas) > 1)
        
        return behaviors
    
    def is_in_center_region(self, center: List[int], frame_width: int = 640, 
                           frame_height: int = 480) -> bool:
        """Check if a point is in the center region of the frame"""
        center_x, center_y = center
        center_region_width = frame_width // 3
        center_region_height = frame_height // 3
        
        return (frame_width//2 - center_region_width//2 < center_x < frame_width//2 + center_region_width//2 and
                frame_height//2 - center_region_height//2 < center_y < frame_height//2 + center_region_height//2)
    
    def update_activity_history(self, activity_level: float, timestamp: float):
        """Update the activity history"""
        self.activity_history.append({
            'timestamp': timestamp,
            'activity_level': activity_level
        })
        
        if activity_level > self.activity_threshold:
            self.last_activity_time = timestamp
    
    def generate_activity_summary(self) -> Dict:
        """Generate a summary of recent activity"""
        if not self.activity_history:
            return {
                'average_activity': 0.0,
                'activity_duration': 0.0,
                'is_active': False,
                'activity_trend': 'stable'
            }
        
        current_time = time.time()
        recent_activities = [entry for entry in self.activity_history 
                           if current_time - entry['timestamp'] < 60]  # Last minute
        
        if not recent_activities:
            return {
                'average_activity': 0.0,
                'activity_duration': 0.0,
                'is_active': False,
                'activity_trend': 'stable'
            }
        
        # Calculate average activity
        avg_activity = sum(entry['activity_level'] for entry in recent_activities) / len(recent_activities)
        
        # Calculate activity duration
        activity_duration = current_time - self.last_activity_time
        
        # Determine if currently active
        is_active = avg_activity > self.activity_threshold
        
        # Calculate activity trend
        if len(recent_activities) >= 2:
            recent_avg = sum(entry['activity_level'] for entry in recent_activities[-5:]) / min(5, len(recent_activities))
            older_avg = sum(entry['activity_level'] for entry in recent_activities[:-5]) / max(1, len(recent_activities) - 5)
            
            if recent_avg > older_avg * 1.2:
                trend = 'increasing'
            elif recent_avg < older_avg * 0.8:
                trend = 'decreasing'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'average_activity': avg_activity,
            'activity_duration': activity_duration,
            'is_active': is_active,
            'activity_trend': trend
        }
    
    def detect_violations(self, behavior_analysis: Dict, object_analysis: Dict) -> List[Dict]:
        """Detect potential violations based on behavior and object analysis"""
        violations = []
        current_time = time.time()
        
        # Check for selling without placing items on table
        if (behavior_analysis['behaviors']['handling_items'] and 
            not object_analysis.get('items_on_table', False)):
            violations.append({
                'type': 'item_sold_without_table',
                'description': 'Sales person handling items without placing them on designated table',
                'severity': 2,
                'timestamp': current_time,
                'confidence': behavior_analysis['activity_level']
            })
        
        # Check for excessive activity without table items
        if (behavior_analysis['activity_summary']['is_active'] and 
            behavior_analysis['activity_level'] > 0.5 and
            not object_analysis.get('items_on_table', False)):
            violations.append({
                'type': 'suspicious_activity',
                'description': 'High activity level without items on table',
                'severity': 1,
                'timestamp': current_time,
                'confidence': behavior_analysis['activity_level']
            })
        
        # Check for prolonged inactivity
        if (behavior_analysis['activity_summary']['activity_duration'] > 300 and  # 5 minutes
            behavior_analysis['activity_summary']['average_activity'] < 0.1):
            violations.append({
                'type': 'prolonged_inactivity',
                'description': 'Sales person inactive for extended period',
                'severity': 1,
                'timestamp': current_time,
                'confidence': 0.8
            })
        
        return violations
    
    def draw_analysis(self, frame: np.ndarray, analysis: Dict) -> np.ndarray:
        """Draw analysis results on the frame"""
        frame_copy = frame.copy()
        
        # Draw motion areas
        for area in analysis['motion_areas']:
            x1, y1, x2, y2 = area['bbox']
            cv2.rectangle(frame_copy, (x1, y1), (x2, y2), (0, 255, 255), 2)
        
        # Draw activity level indicator
        activity_level = analysis['activity_level']
        cv2.rectangle(frame_copy, (10, 10), (210, 50), (0, 0, 0), -1)
        cv2.putText(frame_copy, f"Activity: {activity_level:.2f}", (15, 30),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
        
        # Draw behavior indicators
        behaviors = analysis['behaviors']
        y_offset = 60
        for behavior, active in behaviors.items():
            color = (0, 255, 0) if active else (0, 0, 255)
            cv2.putText(frame_copy, f"{behavior}: {'YES' if active else 'NO'}", 
                       (15, y_offset), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
            y_offset += 20
        
        return frame_copy
