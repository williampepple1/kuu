"""
Configuration file for the business accountability system
"""
import os

# Camera Configuration
CAMERA_CONFIG = {
    'sales_person_camera': {
        'id': 0,  # Camera index for sales person monitoring
        'resolution': (640, 480),
        'fps': 30
    },
    'table_camera': {
        'id': 1,  # Camera index for table monitoring
        'resolution': (640, 480),
        'fps': 30
    }
}

# Table/Designated Area Configuration
TABLE_CONFIG = {
    'table_region': {
        'x': 100,  # Top-left x coordinate
        'y': 100,  # Top-left y coordinate
        'width': 400,  # Width of the table area
        'height': 300   # Height of the table area
    },
    'detection_threshold': 0.5,  # Confidence threshold for object detection
    'min_object_size': 20  # Minimum object size in pixels
}

# YOLO Model Configuration
MODEL_CONFIG = {
    'model_path': 'yolov8n.pt',  # YOLOv8 nano model
    'confidence_threshold': 0.5,
    'iou_threshold': 0.45
}

# Database Configuration
DATABASE_CONFIG = {
    'db_path': 'business_accountability.db',
    'backup_interval': 3600  # Backup every hour (in seconds)
}

# Logging Configuration
LOGGING_CONFIG = {
    'log_level': 'INFO',
    'log_file': 'system.log',
    'max_log_size': 10 * 1024 * 1024,  # 10MB
    'backup_count': 5
}

# Alert Configuration
ALERT_CONFIG = {
    'violation_threshold': 3,  # Number of violations before alert
    'alert_cooldown': 300,  # 5 minutes cooldown between alerts
    'enable_notifications': True
}

# File Paths
PATHS = {
    'models_dir': 'models',
    'data_dir': 'data',
    'logs_dir': 'logs',
    'exports_dir': 'exports'
}

# Create necessary directories
for path in PATHS.values():
    os.makedirs(path, exist_ok=True)
