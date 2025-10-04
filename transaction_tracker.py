"""
Transaction tracking and accountability system
"""
import time
import threading
from typing import Dict, List, Optional, Tuple
from collections import deque
import config
from database import DatabaseManager
from object_detector import ObjectDetector
from behavior_analyzer import BehaviorAnalyzer

class TransactionTracker:
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.object_detector = ObjectDetector()
        self.behavior_analyzer = BehaviorAnalyzer()
        
        # Transaction state
        self.current_transaction = None
        self.transaction_history = deque(maxlen=1000)
        self.violation_count = 0
        self.last_violation_time = 0
        
        # Threading
        self.running = False
        self.tracking_thread = None
        
        # Alert system
        self.alert_callbacks = []
        
    def start_tracking(self):
        """Start the transaction tracking system"""
        self.running = True
        self.tracking_thread = threading.Thread(target=self._tracking_loop, daemon=True)
        self.tracking_thread.start()
        print("Transaction tracking started")
    
    def stop_tracking(self):
        """Stop the transaction tracking system"""
        self.running = False
        if self.tracking_thread:
            self.tracking_thread.join(timeout=2)
        print("Transaction tracking stopped")
    
    def _tracking_loop(self):
        """Main tracking loop"""
        while self.running:
            try:
                # This would be called with actual camera frames in the main system
                # For now, we'll simulate the tracking logic
                time.sleep(0.1)  # 10 FPS tracking
            except Exception as e:
                print(f"Error in tracking loop: {e}")
                time.sleep(1)
    
    def process_frames(self, sales_person_frame, table_frame) -> Dict:
        """Process frames from both cameras and track transactions"""
        current_time = time.time()
        
        # Analyze sales person behavior
        behavior_analysis = self.behavior_analyzer.analyze_frame(sales_person_frame)
        
        # Analyze table for items
        items_on_table, table_detections = self.object_detector.is_item_on_table(table_frame)
        
        # Create object analysis
        object_analysis = {
            'items_on_table': items_on_table,
            'detections': table_detections,
            'item_count': len(table_detections)
        }
        
        # Detect violations
        violations = self.behavior_analyzer.detect_violations(behavior_analysis, object_analysis)
        
        # Process transaction
        transaction_result = self._process_transaction(
            behavior_analysis, object_analysis, violations, current_time
        )
        
        # Log to database
        self._log_transaction(transaction_result)
        
        # Handle violations
        if violations:
            self._handle_violations(violations, current_time)
        
        return {
            'timestamp': current_time,
            'behavior_analysis': behavior_analysis,
            'object_analysis': object_analysis,
            'violations': violations,
            'transaction_result': transaction_result
        }
    
    def _process_transaction(self, behavior_analysis: Dict, object_analysis: Dict, 
                           violations: List[Dict], timestamp: float) -> Dict:
        """Process a single transaction"""
        transaction = {
            'timestamp': timestamp,
            'item_detected': object_analysis['items_on_table'],
            'item_placed_on_table': object_analysis['items_on_table'],
            'sales_person_activity': self._classify_activity(behavior_analysis),
            'violation_detected': len(violations) > 0,
            'violation_types': [v['type'] for v in violations],
            'confidence_score': behavior_analysis['activity_level'],
            'metadata': {
                'behavior_behaviors': behavior_analysis['behaviors'],
                'object_count': object_analysis['item_count'],
                'activity_summary': behavior_analysis['activity_summary']
            }
        }
        
        # Update current transaction state
        self._update_transaction_state(transaction)
        
        return transaction
    
    def _classify_activity(self, behavior_analysis: Dict) -> str:
        """Classify the sales person's activity"""
        behaviors = behavior_analysis['behaviors']
        activity_level = behavior_analysis['activity_level']
        
        if behaviors['handling_items'] and behaviors['interacting_with_customer']:
            return 'selling_with_customer'
        elif behaviors['handling_items']:
            return 'handling_items'
        elif behaviors['moving']:
            return 'moving_around'
        elif behaviors['standing']:
            return 'standing_idle'
        elif activity_level > 0.3:
            return 'active'
        else:
            return 'inactive'
    
    def _update_transaction_state(self, transaction: Dict):
        """Update the current transaction state"""
        self.current_transaction = transaction
        self.transaction_history.append(transaction)
        
        # Keep only recent history
        if len(self.transaction_history) > 1000:
            self.transaction_history.popleft()
    
    def _log_transaction(self, transaction: Dict):
        """Log transaction to database"""
        try:
            self.db_manager.log_transaction(
                item_detected=transaction['item_detected'],
                item_placed_on_table=transaction['item_placed_on_table'],
                sales_person_activity=transaction['sales_person_activity'],
                violation_detected=transaction['violation_detected'],
                violation_type=','.join(transaction['violation_types']) if transaction['violation_types'] else None,
                confidence_score=transaction['confidence_score'],
                metadata=transaction['metadata']
            )
        except Exception as e:
            print(f"Error logging transaction: {e}")
    
    def _handle_violations(self, violations: List[Dict], timestamp: float):
        """Handle detected violations"""
        for violation in violations:
            # Log violation to database
            self.db_manager.log_violation(
                violation_type=violation['type'],
                description=violation['description'],
                severity=violation['severity'],
                metadata={
                    'confidence': violation['confidence'],
                    'timestamp': timestamp
                }
            )
            
            # Update violation count
            self.violation_count += 1
            self.last_violation_time = timestamp
            
            # Check for alert conditions
            self._check_alert_conditions(violation)
    
    def _check_alert_conditions(self, violation: Dict):
        """Check if alert conditions are met"""
        current_time = time.time()
        
        # Check violation threshold
        if self.violation_count >= config.ALERT_CONFIG['violation_threshold']:
            # Check cooldown period
            if current_time - self.last_violation_time > config.ALERT_CONFIG['alert_cooldown']:
                self._trigger_alert(violation)
    
    def _trigger_alert(self, violation: Dict):
        """Trigger an alert"""
        alert_data = {
            'timestamp': time.time(),
            'violation': violation,
            'violation_count': self.violation_count,
            'message': f"Alert: {violation['description']}"
        }
        
        # Call registered alert callbacks
        for callback in self.alert_callbacks:
            try:
                callback(alert_data)
            except Exception as e:
                print(f"Error in alert callback: {e}")
        
        print(f"ALERT: {alert_data['message']}")
    
    def register_alert_callback(self, callback):
        """Register a callback for alerts"""
        self.alert_callbacks.append(callback)
    
    def get_transaction_summary(self, hours: int = 24) -> Dict:
        """Get transaction summary for the last N hours"""
        current_time = time.time()
        cutoff_time = current_time - (hours * 3600)
        
        # Filter recent transactions
        recent_transactions = [
            t for t in self.transaction_history 
            if t['timestamp'] >= cutoff_time
        ]
        
        if not recent_transactions:
            return {
                'total_transactions': 0,
                'violations': 0,
                'items_on_table': 0,
                'items_sold_without_table': 0,
                'activity_summary': {}
            }
        
        # Calculate statistics
        total_transactions = len(recent_transactions)
        violations = sum(1 for t in recent_transactions if t['violation_detected'])
        items_on_table = sum(1 for t in recent_transactions if t['item_placed_on_table'])
        items_sold_without_table = sum(1 for t in recent_transactions 
                                     if t['item_detected'] and not t['item_placed_on_table'])
        
        # Activity summary
        activities = [t['sales_person_activity'] for t in recent_transactions]
        activity_counts = {}
        for activity in activities:
            activity_counts[activity] = activity_counts.get(activity, 0) + 1
        
        return {
            'total_transactions': total_transactions,
            'violations': violations,
            'items_on_table': items_on_table,
            'items_sold_without_table': items_sold_without_table,
            'activity_summary': activity_counts,
            'violation_rate': violations / total_transactions if total_transactions > 0 else 0,
            'compliance_rate': (total_transactions - violations) / total_transactions if total_transactions > 0 else 1.0
        }
    
    def get_violation_report(self, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get violation report from database"""
        return self.db_manager.get_violations(start_date, end_date)
    
    def reset_violation_count(self):
        """Reset the violation count"""
        self.violation_count = 0
        self.last_violation_time = 0
        print("Violation count reset")
    
    def get_current_status(self) -> Dict:
        """Get current system status"""
        return {
            'running': self.running,
            'current_transaction': self.current_transaction,
            'violation_count': self.violation_count,
            'last_violation_time': self.last_violation_time,
            'transaction_history_size': len(self.transaction_history)
        }
