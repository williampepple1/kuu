"""
Database management for the business accountability system
"""
import sqlite3
import json
from datetime import datetime
from typing import List, Dict, Optional
import config

class DatabaseManager:
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_CONFIG['db_path']
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create transactions table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS transactions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                item_detected BOOLEAN,
                item_placed_on_table BOOLEAN,
                sales_person_activity TEXT,
                violation_detected BOOLEAN,
                violation_type TEXT,
                confidence_score REAL,
                image_path TEXT,
                metadata TEXT
            )
        ''')
        
        # Create violations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS violations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                violation_type TEXT,
                description TEXT,
                severity INTEGER,
                resolved BOOLEAN DEFAULT FALSE,
                image_path TEXT,
                metadata TEXT
            )
        ''')
        
        # Create daily_summary table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS daily_summary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE,
                total_transactions INTEGER,
                violations_count INTEGER,
                items_on_table INTEGER,
                items_sold_without_table INTEGER,
                sales_person_active_time INTEGER,
                summary_data TEXT
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_transaction(self, item_detected: bool, item_placed_on_table: bool, 
                       sales_person_activity: str, violation_detected: bool = False,
                       violation_type: str = None, confidence_score: float = 0.0,
                       image_path: str = None, metadata: Dict = None):
        """Log a transaction event"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor.execute('''
            INSERT INTO transactions 
            (item_detected, item_placed_on_table, sales_person_activity, 
             violation_detected, violation_type, confidence_score, image_path, metadata)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (item_detected, item_placed_on_table, sales_person_activity,
              violation_detected, violation_type, confidence_score, image_path, metadata_json))
        
        conn.commit()
        conn.close()
    
    def log_violation(self, violation_type: str, description: str, 
                     severity: int = 1, image_path: str = None, metadata: Dict = None):
        """Log a violation event"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        metadata_json = json.dumps(metadata) if metadata else None
        
        cursor.execute('''
            INSERT INTO violations 
            (violation_type, description, severity, image_path, metadata)
            VALUES (?, ?, ?, ?, ?)
        ''', (violation_type, description, severity, image_path, metadata_json))
        
        conn.commit()
        conn.close()
    
    def get_violations(self, start_date: str = None, end_date: str = None) -> List[Dict]:
        """Get violations within date range"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT * FROM violations"
        params = []
        
        if start_date and end_date:
            query += " WHERE timestamp BETWEEN ? AND ?"
            params.extend([start_date, end_date])
        elif start_date:
            query += " WHERE timestamp >= ?"
            params.append(start_date)
        elif end_date:
            query += " WHERE timestamp <= ?"
            params.append(end_date)
        
        query += " ORDER BY timestamp DESC"
        
        cursor.execute(query, params)
        columns = [description[0] for description in cursor.description]
        results = [dict(zip(columns, row)) for row in cursor.fetchall()]
        
        conn.close()
        return results
    
    def get_daily_summary(self, date: str) -> Optional[Dict]:
        """Get daily summary for a specific date"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM daily_summary WHERE date = ?', (date,))
        row = cursor.fetchone()
        
        if row:
            columns = [description[0] for description in cursor.description]
            result = dict(zip(columns, row))
        else:
            result = None
        
        conn.close()
        return result
    
    def generate_daily_summary(self, date: str):
        """Generate and store daily summary"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get transaction data for the day
        cursor.execute('''
            SELECT 
                COUNT(*) as total_transactions,
                SUM(CASE WHEN violation_detected = 1 THEN 1 ELSE 0 END) as violations_count,
                SUM(CASE WHEN item_placed_on_table = 1 THEN 1 ELSE 0 END) as items_on_table,
                SUM(CASE WHEN item_detected = 1 AND item_placed_on_table = 0 THEN 1 ELSE 0 END) as items_sold_without_table
            FROM transactions 
            WHERE DATE(timestamp) = ?
        ''', (date,))
        
        stats = cursor.fetchone()
        
        if stats[0] > 0:  # If there are transactions
            cursor.execute('''
                INSERT OR REPLACE INTO daily_summary 
                (date, total_transactions, violations_count, items_on_table, 
                 items_sold_without_table, sales_person_active_time, summary_data)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (date, stats[0], stats[1], stats[2], stats[3], 0, json.dumps({})))
        
        conn.commit()
        conn.close()
