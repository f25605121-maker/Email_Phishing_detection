"""
Database Layer for Phishing Detection System
Uses SQLite for persistence of emails, feedback, and analytics
"""
import sqlite3
import json
from datetime import datetime
from config import Config
from logger import setup_logger

logger = setup_logger(__name__)

class Database:
    """SQLite database handler"""
    
    def __init__(self, db_path="phishing_detection.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize database tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            # Table: Analyzed Emails
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS emails (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_hash TEXT UNIQUE,
                    sender TEXT,
                    subject TEXT,
                    preview TEXT,
                    full_content TEXT,
                    prediction_result TEXT,
                    confidence REAL,
                    alert_level TEXT,
                    url_analysis TEXT,
                    sender_analysis TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    source TEXT,
                    user_id INTEGER
                )
            ''')
            
            # Table: User Feedback
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email_id INTEGER,
                    actual_result TEXT,
                    predicted_result TEXT,
                    is_correct INTEGER,
                    confidence REAL,
                    comment TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(email_id) REFERENCES emails(id)
                )
            ''')
            
            # Table: Users
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT UNIQUE,
                    email TEXT UNIQUE,
                    role TEXT,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_login DATETIME
                )
            ''')
            
            # Table: Analysis Statistics
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS statistics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    date DATE,
                    total_scanned INTEGER,
                    phishing_detected INTEGER,
                    legitimate_count INTEGER,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(user_id) REFERENCES users(id)
                )
            ''')
            
            # Table: Model Performance
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS model_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    model_name TEXT,
                    accuracy REAL,
                    precision REAL,
                    recall REAL,
                    f1_score REAL,
                    test_date DATETIME,
                    total_samples INTEGER
                )
            ''')
            
            # Indexes
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_email_hash ON emails(email_hash)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON emails(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_user_id ON emails(user_id)')
            
            conn.commit()
            logger.info("Database initialized successfully")
        except Exception as e:
            logger.error(f"Database initialization error: {str(e)}")
        finally:
            conn.close()
    
    def insert_email(self, email_data):
        """
        Insert analyzed email into database
        
        Args:
            email_data (dict): Email analysis data
            
        Returns:
            int: Email ID
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO emails 
                (email_hash, sender, subject, preview, full_content, prediction_result, 
                 confidence, alert_level, url_analysis, sender_analysis, source, user_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                email_data.get('hash'),
                email_data.get('sender'),
                email_data.get('subject'),
                email_data.get('preview'),
                email_data.get('full_content'),
                email_data.get('result'),
                email_data.get('confidence'),
                email_data.get('alert'),
                json.dumps(email_data.get('url_analysis', {})),
                json.dumps(email_data.get('sender_analysis', {})),
                email_data.get('source', 'api'),
                email_data.get('user_id')
            ))
            
            email_id = cursor.lastrowid
            conn.commit()
            return email_id
        except Exception as e:
            logger.error(f"Error inserting email: {str(e)}")
            return None
        finally:
            conn.close()
    
    def insert_feedback(self, email_id, actual_result, predicted_result, comment=""):
        """
        Insert user feedback for correcting predictions
        
        Args:
            email_id (int): Email ID
            actual_result (str): Actual classification (PHISHING/LEGITIMATE)
            predicted_result (str): Model prediction
            comment (str): User comment
            
        Returns:
            bool: Success status
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            is_correct = 1 if actual_result == predicted_result else 0
            
            cursor.execute('''
                INSERT INTO feedback 
                (email_id, actual_result, predicted_result, is_correct, comment)
                VALUES (?, ?, ?, ?, ?)
            ''', (email_id, actual_result, predicted_result, is_correct, comment))
            
            conn.commit()
            logger.info(f"Feedback recorded for email {email_id}")
            return True
        except Exception as e:
            logger.error(f"Error inserting feedback: {str(e)}")
            return False
        finally:
            conn.close()
    
    def get_statistics(self, user_id=None, days=30):
        """
        Get statistics for dashboard
        
        Args:
            user_id (int): Filter by user (optional)
            days (int): Number of recent days to include
            
        Returns:
            dict: Statistics data
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            query = '''
                SELECT 
                    COUNT(*) as total,
                    SUM(CASE WHEN prediction_result = 'PHISHING' THEN 1 ELSE 0 END) as phishing,
                    SUM(CASE WHEN prediction_result = 'LEGITIMATE' THEN 1 ELSE 0 END) as legitimate,
                    AVG(confidence) as avg_confidence
                FROM emails
                WHERE datetime(timestamp) > datetime('now', '-' || ? || ' days')
            '''
            
            params = [days]
            if user_id:
                query += " AND user_id = ?"
                params.append(user_id)
            
            cursor.execute(query, params)
            row = cursor.fetchone()
            
            stats = {
                "total_scanned": row[0] or 0,
                "phishing_detected": row[1] or 0,
                "legitimate": row[2] or 0,
                "average_confidence": round(row[3] or 0, 2),
                "period_days": days
            }
            
            return stats
        except Exception as e:
            logger.error(f"Error fetching statistics: {str(e)}")
            return {}
        finally:
            conn.close()
    
    def get_feedback_accuracy(self):
        """
        Get model accuracy from user feedback
        
        Returns:
            dict: Accuracy metrics
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT 
                    COUNT(*) as total,
                    SUM(is_correct) as correct,
                    SUM(CASE WHEN is_correct = 1 THEN 1 ELSE 0 END) * 100.0 / COUNT(*) as accuracy
                FROM feedback
            ''')
            
            row = cursor.fetchone()
            
            return {
                "total_feedback": row[0] or 0,
                "correct_predictions": row[1] or 0,
                "accuracy_percent": round(row[2] or 0, 2)
            }
        except Exception as e:
            logger.error(f"Error calculating feedback accuracy: {str(e)}")
            return {"total_feedback": 0, "correct_predictions": 0, "accuracy_percent": 0}
        finally:
            conn.close()
    
    def get_time_series_data(self, days=30):
        """
        Get time-series data for charts
        
        Args:
            days (int): Number of days
            
        Returns:
            list: Time-series data points
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT 
                    DATE(timestamp) as date,
                    COUNT(*) as total,
                    SUM(CASE WHEN prediction_result = 'PHISHING' THEN 1 ELSE 0 END) as phishing
                FROM emails
                WHERE datetime(timestamp) > datetime('now', '-' || ? || ' days')
                GROUP BY DATE(timestamp)
                ORDER BY date ASC
            ''', (days,))
            
            data = []
            for row in cursor.fetchall():
                data.append({
                    "date": row[0],
                    "total": row[1],
                    "phishing": row[2],
                    "legitimate": row[1] - (row[2] or 0)
                })
            
            return data
        except Exception as e:
            logger.error(f"Error fetching time-series data: {str(e)}")
            return []
        finally:
            conn.close()
    
    def get_false_positives(self, limit=10):
        """Get emails incorrectly classified as phishing"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT e.id, e.subject, e.confidence, f.comment
                FROM emails e
                LEFT JOIN feedback f ON e.id = f.email_id
                WHERE f.actual_result = 'LEGITIMATE' AND f.predicted_result = 'PHISHING'
                ORDER BY e.timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            return [{"id": row[0], "subject": row[1], "confidence": row[2], "comment": row[3]} 
                    for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_false_negatives(self, limit=10):
        """Get emails incorrectly classified as legitimate"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT e.id, e.subject, e.confidence, f.comment
                FROM emails e
                LEFT JOIN feedback f ON e.id = f.email_id
                WHERE f.actual_result = 'PHISHING' AND f.predicted_result = 'LEGITIMATE'
                ORDER BY e.timestamp DESC
                LIMIT ?
            ''', (limit,))
            
            return [{"id": row[0], "subject": row[1], "confidence": row[2], "comment": row[3]} 
                    for row in cursor.fetchall()]
        finally:
            conn.close()
    
    def get_all_feedback(self):
        """Get all user feedback records"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT id, email_id, actual_result, predicted_result, comment, timestamp
                FROM feedback
                ORDER BY timestamp DESC
            ''')
            
            return [{
                "id": row[0],
                "email_hash": row[1],
                "user_correction": row[2],
                "predicted_label": row[3],
                "comment": row[4],
                "timestamp": row[5]
            } for row in cursor.fetchall()]
        finally:
            conn.close()
