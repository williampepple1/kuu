# Business Accountability System

A computer vision-based system that brings accountability to small-scale businesses by monitoring sales person behavior and tracking items placed on a designated table.

## Features

- **Dual Camera Monitoring**: One camera monitors sales person behavior, another tracks items on a designated table
- **Object Detection**: Uses YOLO for real-time object detection on the table
- **Behavior Analysis**: Monitors sales person activities and detects violations
- **Transaction Tracking**: Records all transactions and violations
- **Database Storage**: SQLite database for storing transactions and violations
- **User Interface**: Tkinter-based GUI for monitoring and reporting
- **Real-time Alerts**: Automatic alerts for violations and suspicious activities

## System Requirements

- Python 3.8+
- OpenCV
- YOLO (Ultralytics)
- SQLite3
- Tkinter
- Matplotlib
- Seaborn
- Pandas

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd business-accountability-system
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Download YOLO model (will be downloaded automatically on first run):
```bash
# The system will automatically download yolov8n.pt on first run
```

## Hardware Setup

### Camera Configuration
- **Sales Person Camera**: Position to monitor sales person activities
- **Table Camera**: Position to monitor the designated table/point where items should be placed

### Table Region Configuration
- Configure the table region coordinates in the settings
- The system will only detect objects within this region
- Items placed outside this region are considered violations

## Usage

### 1. Basic Usage

```python
from main_system import BusinessAccountabilitySystem

# Initialize system
system = BusinessAccountabilitySystem()
system.initialize_system()

# Start monitoring
system.start_system()

# Get live feeds
sales_frame = system.get_live_feed('sales_person')
table_frame = system.get_live_feed('table')

# Stop system
system.stop_system()
```

### 2. GUI Application

```bash
python user_interface.py
```

The GUI provides:
- Live camera feeds
- Real-time statistics
- Violation reports
- System settings
- Export functionality

### 3. Test System

```bash
python test_system.py
```

## Configuration

### Camera Settings
Edit `config.py` to configure camera settings:

```python
CAMERA_CONFIG = {
    'sales_person_camera': {
        'id': 0,  # Camera index
        'resolution': (640, 480),
        'fps': 30
    },
    'table_camera': {
        'id': 1,  # Camera index
        'resolution': (640, 480),
        'fps': 30
    }
}
```

### Table Region
Configure the table region for object detection:

```python
TABLE_CONFIG = {
    'table_region': {
        'x': 100,      # Top-left x coordinate
        'y': 100,      # Top-left y coordinate
        'width': 400,  # Width of the table area
        'height': 300  # Height of the table area
    }
}
```

## System Components

### 1. Camera Manager (`camera_manager.py`)
- Manages multiple camera feeds
- Handles camera initialization and cleanup
- Provides frame queuing for smooth processing

### 2. Object Detector (`object_detector.py`)
- YOLO-based object detection
- Tracks objects on the designated table
- Monitors object changes and movements

### 3. Behavior Analyzer (`behavior_analyzer.py`)
- Analyzes sales person behavior
- Detects motion and activities
- Identifies potential violations

### 4. Transaction Tracker (`transaction_tracker.py`)
- Tracks all transactions
- Records violations
- Manages alerts and notifications

### 5. Database Manager (`database.py`)
- SQLite database operations
- Stores transactions and violations
- Generates reports and summaries

## Violation Types

The system detects several types of violations:

1. **Item Sold Without Table**: Sales person handling items without placing them on the designated table
2. **Suspicious Activity**: High activity level without items on table
3. **Prolonged Inactivity**: Sales person inactive for extended periods

## Database Schema

### Transactions Table
- `id`: Primary key
- `timestamp`: Transaction timestamp
- `item_detected`: Whether items were detected
- `item_placed_on_table`: Whether items were placed on table
- `sales_person_activity`: Activity classification
- `violation_detected`: Whether violation was detected
- `violation_type`: Type of violation
- `confidence_score`: Detection confidence

### Violations Table
- `id`: Primary key
- `timestamp`: Violation timestamp
- `violation_type`: Type of violation
- `description`: Violation description
- `severity`: Violation severity (1-3)
- `resolved`: Whether violation was resolved

## API Reference

### BusinessAccountabilitySystem

#### Methods
- `initialize_system()`: Initialize the system
- `start_system()`: Start monitoring
- `stop_system()`: Stop monitoring
- `get_live_feed(camera_name)`: Get live camera feed
- `get_transaction_summary(hours)`: Get transaction summary
- `get_violation_report(start_date, end_date)`: Get violation report
- `reset_violation_count()`: Reset violation count

### ObjectDetector

#### Methods
- `detect_objects(frame)`: Detect objects in frame
- `is_item_on_table(frame)`: Check if items are on table
- `draw_detections(frame, detections)`: Draw detection results

### BehaviorAnalyzer

#### Methods
- `analyze_frame(frame)`: Analyze behavior in frame
- `detect_violations(behavior_analysis, object_analysis)`: Detect violations
- `draw_analysis(frame, analysis)`: Draw analysis results

## Troubleshooting

### Common Issues

1. **Camera not detected**: Check camera connections and indices
2. **YOLO model not found**: Ensure internet connection for automatic download
3. **Database errors**: Check file permissions and disk space
4. **Performance issues**: Reduce frame rate or resolution

### Debug Mode

Enable debug mode in `config.py`:

```python
LOGGING_CONFIG = {
    'log_level': 'DEBUG',
    # ... other settings
}
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue on the GitHub repository.

## Future Enhancements

- Machine learning-based behavior recognition
- Integration with POS systems
- Mobile app for remote monitoring
- Advanced analytics and reporting
- Multi-location support
