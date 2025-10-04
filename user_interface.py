"""
User interface for monitoring and reporting
"""
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import time
from datetime import datetime, timedelta
import cv2
import numpy as np
from PIL import Image, ImageTk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
import pandas as pd
from main_system import BusinessAccountabilitySystem

class BusinessAccountabilityUI:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Business Accountability System")
        self.root.geometry("1200x800")
        
        # Initialize system
        self.system = BusinessAccountabilitySystem()
        self.system_initialized = False
        
        # UI variables
        self.live_feed_running = False
        self.update_thread = None
        
        # Create UI
        self.create_widgets()
        self.setup_layout()
        
        # Initialize system
        self.initialize_system()
    
    def create_widgets(self):
        """Create all UI widgets"""
        # Main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        
        # Live monitoring tab
        self.create_live_monitoring_tab()
        
        # Statistics tab
        self.create_statistics_tab()
        
        # Violations tab
        self.create_violations_tab()
        
        # Settings tab
        self.create_settings_tab()
        
        # Status bar
        self.create_status_bar()
    
    def create_live_monitoring_tab(self):
        """Create live monitoring tab"""
        self.live_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.live_frame, text="Live Monitoring")
        
        # Control panel
        control_frame = ttk.Frame(self.live_frame)
        control_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.start_button = ttk.Button(control_frame, text="Start System", 
                                     command=self.start_system)
        self.start_button.pack(side=tk.LEFT, padx=5)
        
        self.stop_button = ttk.Button(control_frame, text="Stop System", 
                                    command=self.stop_system, state=tk.DISABLED)
        self.stop_button.pack(side=tk.LEFT, padx=5)
        
        self.reset_button = ttk.Button(control_frame, text="Reset Violations", 
                                     command=self.reset_violations)
        self.reset_button.pack(side=tk.LEFT, padx=5)
        
        # Live feed frames
        feed_frame = ttk.Frame(self.live_frame)
        feed_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Sales person camera
        sales_frame = ttk.LabelFrame(feed_frame, text="Sales Person Camera")
        sales_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.sales_canvas = tk.Canvas(sales_frame, width=320, height=240)
        self.sales_canvas.pack(padx=5, pady=5)
        
        # Table camera
        table_frame = ttk.LabelFrame(feed_frame, text="Table Camera")
        table_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        self.table_canvas = tk.Canvas(table_frame, width=320, height=240)
        self.table_canvas.pack(padx=5, pady=5)
        
        # Status information
        status_frame = ttk.LabelFrame(self.live_frame, text="System Status")
        status_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.status_text = tk.Text(status_frame, height=6, width=80)
        self.status_text.pack(padx=5, pady=5)
        
        # Scrollbar for status text
        status_scrollbar = ttk.Scrollbar(status_frame, orient=tk.VERTICAL, command=self.status_text.yview)
        status_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.status_text.config(yscrollcommand=status_scrollbar.set)
    
    def create_statistics_tab(self):
        """Create statistics tab"""
        self.stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.stats_frame, text="Statistics")
        
        # Time range selection
        time_frame = ttk.Frame(self.stats_frame)
        time_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(time_frame, text="Time Range:").pack(side=tk.LEFT)
        self.time_range_var = tk.StringVar(value="24")
        time_combo = ttk.Combobox(time_frame, textvariable=self.time_range_var, 
                                 values=["1", "6", "12", "24", "48", "72"])
        time_combo.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(time_frame, text="Refresh", 
                  command=self.refresh_statistics).pack(side=tk.LEFT, padx=5)
        
        # Statistics display
        self.stats_text = tk.Text(self.stats_frame, height=20, width=80)
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Export button
        ttk.Button(self.stats_frame, text="Export Report", 
                  command=self.export_report).pack(pady=5)
    
    def create_violations_tab(self):
        """Create violations tab"""
        self.violations_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.violations_frame, text="Violations")
        
        # Filter controls
        filter_frame = ttk.Frame(self.violations_frame)
        filter_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(filter_frame, text="Date Range:").pack(side=tk.LEFT)
        self.start_date_var = tk.StringVar()
        self.end_date_var = tk.StringVar()
        
        ttk.Entry(filter_frame, textvariable=self.start_date_var, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Label(filter_frame, text="to").pack(side=tk.LEFT)
        ttk.Entry(filter_frame, textvariable=self.end_date_var, width=12).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(filter_frame, text="Filter", 
                  command=self.filter_violations).pack(side=tk.LEFT, padx=5)
        
        # Violations treeview
        columns = ('Timestamp', 'Type', 'Description', 'Severity')
        self.violations_tree = ttk.Treeview(self.violations_frame, columns=columns, show='headings')
        
        for col in columns:
            self.violations_tree.heading(col, text=col)
            self.violations_tree.column(col, width=150)
        
        self.violations_tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Scrollbar for violations
        violations_scrollbar = ttk.Scrollbar(self.violations_frame, orient=tk.VERTICAL, 
                                           command=self.violations_tree.yview)
        violations_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.violations_tree.config(yscrollcommand=violations_scrollbar.set)
    
    def create_settings_tab(self):
        """Create settings tab"""
        self.settings_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.settings_frame, text="Settings")
        
        # Camera settings
        camera_frame = ttk.LabelFrame(self.settings_frame, text="Camera Settings")
        camera_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(camera_frame, text="Sales Person Camera ID:").pack(anchor=tk.W)
        self.sales_camera_var = tk.StringVar(value="0")
        ttk.Entry(camera_frame, textvariable=self.sales_camera_var).pack(fill=tk.X, padx=5)
        
        ttk.Label(camera_frame, text="Table Camera ID:").pack(anchor=tk.W)
        self.table_camera_var = tk.StringVar(value="1")
        ttk.Entry(camera_frame, textvariable=self.table_camera_var).pack(fill=tk.X, padx=5)
        
        # Table region settings
        table_frame = ttk.LabelFrame(self.settings_frame, text="Table Region")
        table_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ttk.Label(table_frame, text="X:").pack(side=tk.LEFT)
        self.table_x_var = tk.StringVar(value="100")
        ttk.Entry(table_frame, textvariable=self.table_x_var, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(table_frame, text="Y:").pack(side=tk.LEFT)
        self.table_y_var = tk.StringVar(value="100")
        ttk.Entry(table_frame, textvariable=self.table_y_var, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(table_frame, text="Width:").pack(side=tk.LEFT)
        self.table_width_var = tk.StringVar(value="400")
        ttk.Entry(table_frame, textvariable=self.table_width_var, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Label(table_frame, text="Height:").pack(side=tk.LEFT)
        self.table_height_var = tk.StringVar(value="300")
        ttk.Entry(table_frame, textvariable=self.table_height_var, width=8).pack(side=tk.LEFT, padx=2)
        
        ttk.Button(table_frame, text="Apply Settings", 
                  command=self.apply_settings).pack(side=tk.LEFT, padx=10)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ttk.Frame(self.root)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = ttk.Label(self.status_bar, text="Ready")
        self.status_label.pack(side=tk.LEFT, padx=5)
        
        self.time_label = ttk.Label(self.status_bar, text="")
        self.time_label.pack(side=tk.RIGHT, padx=5)
        
        # Update time
        self.update_time()
    
    def setup_layout(self):
        """Setup the layout"""
        self.notebook.pack(fill=tk.BOTH, expand=True)
    
    def initialize_system(self):
        """Initialize the system"""
        try:
            if self.system.initialize_system():
                self.system_initialized = True
                self.log_status("System initialized successfully")
            else:
                self.log_status("Failed to initialize system")
        except Exception as e:
            self.log_status(f"Error initializing system: {e}")
    
    def start_system(self):
        """Start the system"""
        if not self.system_initialized:
            messagebox.showerror("Error", "System not initialized")
            return
        
        try:
            self.system.start_system()
            self.live_feed_running = True
            self.start_button.config(state=tk.DISABLED)
            self.stop_button.config(state=tk.NORMAL)
            self.log_status("System started")
            
            # Start live feed update
            self.start_live_feed_update()
            
        except Exception as e:
            self.log_status(f"Error starting system: {e}")
            messagebox.showerror("Error", f"Failed to start system: {e}")
    
    def stop_system(self):
        """Stop the system"""
        try:
            self.system.stop_system()
            self.live_feed_running = False
            self.start_button.config(state=tk.NORMAL)
            self.stop_button.config(state=tk.DISABLED)
            self.log_status("System stopped")
            
        except Exception as e:
            self.log_status(f"Error stopping system: {e}")
    
    def start_live_feed_update(self):
        """Start live feed update thread"""
        if self.update_thread and self.update_thread.is_alive():
            return
        
        self.update_thread = threading.Thread(target=self.update_live_feeds, daemon=True)
        self.update_thread.start()
    
    def update_live_feeds(self):
        """Update live feeds"""
        while self.live_feed_running:
            try:
                # Get frames
                sales_frame = self.system.get_live_feed('sales_person')
                table_frame = self.system.get_live_feed('table')
                
                if sales_frame is not None:
                    self.update_canvas(self.sales_canvas, sales_frame)
                
                if table_frame is not None:
                    self.update_canvas(self.table_canvas, table_frame)
                
                # Update status
                self.update_status_display()
                
                time.sleep(0.1)  # 10 FPS
                
            except Exception as e:
                print(f"Error updating live feeds: {e}")
                time.sleep(1)
    
    def update_canvas(self, canvas, frame):
        """Update canvas with frame"""
        try:
            # Resize frame to fit canvas
            frame_resized = cv2.resize(frame, (320, 240))
            
            # Convert BGR to RGB
            frame_rgb = cv2.cvtColor(frame_resized, cv2.COLOR_BGR2RGB)
            
            # Convert to PIL Image
            pil_image = Image.fromarray(frame_rgb)
            photo = ImageTk.PhotoImage(pil_image)
            
            # Update canvas
            canvas.delete("all")
            canvas.create_image(0, 0, anchor=tk.NW, image=photo)
            canvas.image = photo  # Keep a reference
            
        except Exception as e:
            print(f"Error updating canvas: {e}")
    
    def update_status_display(self):
        """Update status display"""
        try:
            status = self.system.get_system_status()
            
            status_text = f"System Status: {'Running' if status['running'] else 'Stopped'}\n"
            status_text += f"Frames Processed: {status['session_stats']['total_frames_processed']}\n"
            status_text += f"Violations Detected: {status['session_stats']['violations_detected']}\n"
            status_text += f"Transactions Processed: {status['session_stats']['transactions_processed']}\n"
            
            # Clear and update status text
            self.status_text.delete(1.0, tk.END)
            self.status_text.insert(tk.END, status_text)
            
        except Exception as e:
            print(f"Error updating status: {e}")
    
    def refresh_statistics(self):
        """Refresh statistics display"""
        try:
            hours = int(self.time_range_var.get())
            summary = self.system.get_transaction_summary(hours)
            
            stats_text = f"Statistics for last {hours} hours:\n"
            stats_text += f"Total Transactions: {summary['total_transactions']}\n"
            stats_text += f"Violations: {summary['violations']}\n"
            stats_text += f"Items on Table: {summary['items_on_table']}\n"
            stats_text += f"Items Sold Without Table: {summary['items_sold_without_table']}\n"
            stats_text += f"Violation Rate: {summary['violation_rate']:.2%}\n"
            stats_text += f"Compliance Rate: {summary['compliance_rate']:.2%}\n"
            
            self.stats_text.delete(1.0, tk.END)
            self.stats_text.insert(tk.END, stats_text)
            
        except Exception as e:
            self.log_status(f"Error refreshing statistics: {e}")
    
    def filter_violations(self):
        """Filter violations by date range"""
        try:
            start_date = self.start_date_var.get()
            end_date = self.end_date_var.get()
            
            violations = self.system.get_violation_report(start_date, end_date)
            
            # Clear existing items
            for item in self.violations_tree.get_children():
                self.violations_tree.delete(item)
            
            # Add violations
            for violation in violations:
                self.violations_tree.insert('', tk.END, values=(
                    violation['timestamp'],
                    violation['violation_type'],
                    violation['description'],
                    violation['severity']
                ))
                
        except Exception as e:
            self.log_status(f"Error filtering violations: {e}")
    
    def reset_violations(self):
        """Reset violation count"""
        try:
            self.system.reset_violation_count()
            self.log_status("Violations reset")
        except Exception as e:
            self.log_status(f"Error resetting violations: {e}")
    
    def apply_settings(self):
        """Apply settings"""
        try:
            # Update camera IDs
            config.CAMERA_CONFIG['sales_person_camera']['id'] = int(self.sales_camera_var.get())
            config.CAMERA_CONFIG['table_camera']['id'] = int(self.table_camera_var.get())
            
            # Update table region
            x = int(self.table_x_var.get())
            y = int(self.table_y_var.get())
            width = int(self.table_width_var.get())
            height = int(self.table_height_var.get())
            
            self.system.configure_table_region(x, y, width, height)
            
            self.log_status("Settings applied")
            
        except Exception as e:
            self.log_status(f"Error applying settings: {e}")
    
    def export_report(self):
        """Export report"""
        try:
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
            )
            
            if filename:
                hours = int(self.time_range_var.get())
                summary = self.system.get_transaction_summary(hours)
                
                with open(filename, 'w') as f:
                    f.write(f"Business Accountability Report\n")
                    f.write(f"Generated: {datetime.now()}\n")
                    f.write(f"Time Range: Last {hours} hours\n\n")
                    f.write(f"Total Transactions: {summary['total_transactions']}\n")
                    f.write(f"Violations: {summary['violations']}\n")
                    f.write(f"Compliance Rate: {summary['compliance_rate']:.2%}\n")
                
                self.log_status(f"Report exported to {filename}")
                
        except Exception as e:
            self.log_status(f"Error exporting report: {e}")
    
    def log_status(self, message):
        """Log status message"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.status_label.config(text=f"{timestamp}: {message}")
        print(f"{timestamp}: {message}")
    
    def update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.config(text=current_time)
        self.root.after(1000, self.update_time)
    
    def run(self):
        """Run the application"""
        try:
            self.root.mainloop()
        finally:
            if self.system_initialized:
                self.system.stop_system()

if __name__ == "__main__":
    app = BusinessAccountabilityUI()
    app.run()
