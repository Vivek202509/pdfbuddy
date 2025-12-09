import sqlite3
from datetime import datetime
import os

class Database:
    def __init__(self, db_path=None):
        # Use absolute path for production
        if db_path is None:
            db_path = os.path.join(os.path.dirname(__file__), 'pdfbuddy.db')
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        """Create database connection"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # File conversions history table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                tool_name TEXT NOT NULL,
                original_filename TEXT NOT NULL,
                output_filename TEXT NOT NULL,
                file_size INTEGER,
                status TEXT DEFAULT 'completed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # Session tracking table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT UNIQUE NOT NULL,
                user_id INTEGER,
                ip_address TEXT,
                user_agent TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # File processing stats table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS stats (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                tool_name TEXT NOT NULL,
                files_processed INTEGER DEFAULT 0,
                total_size INTEGER DEFAULT 0,
                date DATE DEFAULT (date('now'))
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def add_conversion(self, user_id, tool_name, original_filename, output_filename, file_size):
        """Record a file conversion"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO conversions (user_id, tool_name, original_filename, output_filename, file_size)
            VALUES (?, ?, ?, ?, ?)
        ''', (user_id, tool_name, original_filename, output_filename, file_size))
        
        # Update stats
        cursor.execute('''
            INSERT INTO stats (tool_name, files_processed, total_size, date)
            VALUES (?, 1, ?, date('now'))
            ON CONFLICT(id) DO UPDATE SET
                files_processed = files_processed + 1,
                total_size = total_size + ?
        ''', (tool_name, file_size, file_size))
        
        conn.commit()
        conn.close()
    
    def get_user_history(self, user_id, limit=50):
        """Get user's conversion history"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT * FROM conversions
            WHERE user_id = ?
            ORDER BY created_at DESC
            LIMIT ?
        ''', (user_id, limit))
        
        results = cursor.fetchall()
        conn.close()
        return [dict(row) for row in results]
    
    def get_stats(self):
        """Get overall statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Total conversions
        cursor.execute('SELECT COUNT(*) as total FROM conversions')
        total_conversions = cursor.fetchone()['total']
        
        # Total users
        cursor.execute('SELECT COUNT(*) as total FROM users')
        total_users = cursor.fetchone()['total']
        
        # Files by tool
        cursor.execute('''
            SELECT tool_name, COUNT(*) as count
            FROM conversions
            GROUP BY tool_name
            ORDER BY count DESC
        ''')
        by_tool = [dict(row) for row in cursor.fetchall()]
        
        # Recent activity
        cursor.execute('''
            SELECT tool_name, original_filename, created_at
            FROM conversions
            ORDER BY created_at DESC
            LIMIT 10
        ''')
        recent = [dict(row) for row in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total_conversions': total_conversions,
            'total_users': total_users,
            'by_tool': by_tool,
            'recent': recent
        }
    
    def create_user(self, email, password):
        """Create a new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                INSERT INTO users (email, password)
                VALUES (?, ?)
            ''', (email, password))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError:
            conn.close()
            return None
    
    def get_user_by_email(self, email):
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM users WHERE email = ?', (email,))
        result = cursor.fetchone()
        conn.close()
        
        return dict(result) if result else None
    
    def create_session(self, session_id, user_id, ip_address, user_agent):
        """Create a new session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO sessions (session_id, user_id, ip_address, user_agent)
            VALUES (?, ?, ?, ?)
        ''', (session_id, user_id, ip_address, user_agent))
        
        conn.commit()
        conn.close()
    
    def update_session_activity(self, session_id):
        """Update last activity timestamp for session"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE sessions
            SET last_activity = CURRENT_TIMESTAMP
            WHERE session_id = ?
        ''', (session_id,))
        
        conn.commit()
        conn.close()
