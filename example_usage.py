"""
Example usage of the Business Accountability System
"""
import time
import numpy as np
import cv2
from main_system import BusinessAccountabilitySystem

def example_basic_usage():
    """Example of basic system usage"""
    print("Business Accountability System - Basic Usage Example")
    print("=" * 50)
    
    # Initialize system
    system = BusinessAccountabilitySystem()
    
    if not system.initialize_system():
        print("Failed to initialize system")
        return
    
    print("System initialized successfully")
    
    # Start system
    system.start_system()
    print("System started")
    
    # Run for a few seconds
    print("Running for 10 seconds...")
    for i in range(100):  # 10 seconds at 10 FPS
        # Get live feeds
        sales_frame = system.get_live_feed('sales_person')
        table_frame = system.get_live_feed('table')
        
        if sales_frame is not None:
            print(f"Sales person frame: {sales_frame.shape}")
        
        if table_frame is not None:
            print(f"Table frame: {table_frame.shape}")
        
        # Get system status
        status = system.get_system_status()
        print(f"Frames processed: {status['session_stats']['total_frames_processed']}")
        
        time.sleep(0.1)
    
    # Get transaction summary
    summary = system.get_transaction_summary(1)  # Last hour
    print(f"Transaction summary: {summary}")
    
    # Stop system
    system.stop_system()
    print("System stopped")

def example_with_simulated_data():
    """Example with simulated camera data"""
    print("Business Accountability System - Simulated Data Example")
    print("=" * 50)
    
    # Initialize system
    system = BusinessAccountabilitySystem()
    
    if not system.initialize_system():
        print("Failed to initialize system")
        return
    
    # Start system
    system.start_system()
    print("System started")
    
    # Simulate some frames
    for i in range(50):  # 5 seconds at 10 FPS
        # Create dummy frames
        sales_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        table_frame = np.random.randint(0, 255, (480, 640, 3), dtype=np.uint8)
        
        # Add some objects to table frame
        if i % 10 == 0:  # Every second
            cv2.rectangle(table_frame, (100, 100), (200, 200), (0, 255, 0), -1)
        
        # Process frames
        result = system.transaction_tracker.process_frames(sales_frame, table_frame)
        
        print(f"Frame {i}: Items on table: {result['object_analysis']['items_on_table']}")
        
        time.sleep(0.1)
    
    # Get final summary
    summary = system.get_transaction_summary(1)
    print(f"Final summary: {summary}")
    
    # Stop system
    system.stop_system()
    print("System stopped")

def example_custom_configuration():
    """Example with custom configuration"""
    print("Business Accountability System - Custom Configuration Example")
    print("=" * 50)
    
    # Initialize system
    system = BusinessAccountabilitySystem()
    
    if not system.initialize_system():
        print("Failed to initialize system")
        return
    
    # Configure table region
    system.configure_table_region(50, 50, 300, 200)
    print("Table region configured")
    
    # Start system
    system.start_system()
    print("System started")
    
    # Run for a short time
    time.sleep(2)
    
    # Get status
    status = system.get_system_status()
    print(f"System status: {status}")
    
    # Stop system
    system.stop_system()
    print("System stopped")

def example_database_operations():
    """Example of database operations"""
    print("Business Accountability System - Database Operations Example")
    print("=" * 50)
    
    from database import DatabaseManager
    
    # Initialize database
    db = DatabaseManager()
    print("Database initialized")
    
    # Log some transactions
    for i in range(5):
        db.log_transaction(
            item_detected=True,
            item_placed_on_table=i % 2 == 0,  # Alternate
            sales_person_activity="handling_items",
            violation_detected=i % 3 == 0,  # Every third
            violation_type="item_sold_without_table" if i % 3 == 0 else None,
            confidence_score=0.8
        )
        print(f"Logged transaction {i}")
    
    # Log some violations
    for i in range(3):
        db.log_violation(
            violation_type="item_sold_without_table",
            description=f"Item sold without placing on table - violation {i}",
            severity=2
        )
        print(f"Logged violation {i}")
    
    # Get violations
    violations = db.get_violations()
    print(f"Total violations: {len(violations)}")
    
    # Generate daily summary
    from datetime import datetime
    today = datetime.now().strftime("%Y-%m-%d")
    db.generate_daily_summary(today)
    print(f"Generated daily summary for {today}")

if __name__ == "__main__":
    print("Business Accountability System Examples")
    print("=" * 40)
    
    # Run examples
    try:
        example_database_operations()
        print("\n" + "=" * 40)
        
        example_custom_configuration()
        print("\n" + "=" * 40)
        
        example_with_simulated_data()
        print("\n" + "=" * 40)
        
        # Uncomment to run with real cameras
        # example_basic_usage()
        
    except Exception as e:
        print(f"Error running examples: {e}")
        import traceback
        traceback.print_exc()
    
    print("\nExamples completed!")
