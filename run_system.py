"""
Main launcher script for the Business Accountability System
"""
import sys
import os
import argparse

def main():
    parser = argparse.ArgumentParser(description='Business Accountability System')
    parser.add_argument('--mode', choices=['gui', 'test', 'headless'], 
                       default='gui', help='Run mode')
    parser.add_argument('--cameras', nargs=2, type=int, 
                       help='Camera IDs for sales person and table cameras')
    parser.add_argument('--table-region', nargs=4, type=int,
                       help='Table region coordinates (x y width height)')
    
    args = parser.parse_args()
    
    if args.mode == 'gui':
        print("Starting GUI application...")
        try:
            from user_interface import BusinessAccountabilityUI
            app = BusinessAccountabilityUI()
            app.run()
        except ImportError as e:
            print(f"Error importing GUI components: {e}")
            print("Please install required dependencies: pip install -r requirements.txt")
            sys.exit(1)
        except Exception as e:
            print(f"Error starting GUI: {e}")
            sys.exit(1)
    
    elif args.mode == 'test':
        print("Running system tests...")
        try:
            from test_system import test_system, test_camera_detection
            test_camera_detection()
            test_system()
        except Exception as e:
            print(f"Error running tests: {e}")
            sys.exit(1)
    
    elif args.mode == 'headless':
        print("Starting headless mode...")
        try:
            from main_system import BusinessAccountabilitySystem
            system = BusinessAccountabilitySystem()
            
            if system.initialize_system():
                print("System initialized successfully")
                system.start_system()
                print("System started. Press Ctrl+C to stop.")
                
                try:
                    while True:
                        import time
                        time.sleep(1)
                except KeyboardInterrupt:
                    print("\nStopping system...")
                    system.stop_system()
                    print("System stopped")
            else:
                print("Failed to initialize system")
                sys.exit(1)
                
        except Exception as e:
            print(f"Error in headless mode: {e}")
            sys.exit(1)

if __name__ == "__main__":
    main()
