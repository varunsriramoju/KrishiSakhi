# Placeholder for db_utils.py
import sqlite3
import hashlib
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple, Any
import os
from KrishiSakhi.config import config

class DatabaseManager:
    """Database manager for Krishi Sakhi application"""
    
    def __init__(self, db_path: str = None):
        self.db_path = db_path or config.DATABASE_PATH
        self.init_database()
    
    def get_connection(self) -> sqlite3.Connection:
        """Get database connection"""
        conn = sqlite3.Connection(self.db_path)
        conn.row_factory = sqlite3.Row  # Enable dict-like access
        return conn
    
    def init_database(self):
        """Initialize database with required tables"""
        # Ensure database directory exists
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        
        # Pre-validate existing DB file by checking SQLite header to avoid connection errors
        if os.path.exists(self.db_path):
            try:
                with open(self.db_path, 'rb') as f:
                    header = f.read(16)
                valid_sqlite = header.startswith(b"SQLite format 3\x00")
                file_empty = os.path.getsize(self.db_path) == 0
                if (not valid_sqlite) or file_empty:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    backup_path = f"{self.db_path}.bak_{timestamp}"
                    try:
                        os.replace(self.db_path, backup_path)
                    except Exception:
                        try:
                            os.remove(self.db_path)
                        except Exception:
                            pass
            except Exception:
                # If we can't read the file, attempt to move it aside
                try:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    os.replace(self.db_path, f"{self.db_path}.bak_{timestamp}")
                except Exception:
                    pass
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                self._create_schema(cursor)
                conn.commit()
        except sqlite3.DatabaseError:
            # If the file exists but is not a valid SQLite DB, back it up and recreate
            if os.path.exists(self.db_path):
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_path = f"{self.db_path}.bak_{timestamp}"
                try:
                    os.replace(self.db_path, backup_path)
                except Exception:
                    # If backup fails, attempt to remove corrupted file
                    try:
                        os.remove(self.db_path)
                    except Exception:
                        pass
            # Recreate a fresh database
            with self.get_connection() as conn:
                cursor = conn.cursor()
                self._create_schema(cursor)
                conn.commit()

    def _create_schema(self, cursor):
        """Create all tables if they do not exist."""
        # Farmers table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS farmers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                phone TEXT,
                email TEXT,
                location TEXT,
                farm_size REAL,
                crop_types TEXT,
                preferred_language TEXT DEFAULT 'en',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Activity logs table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS activity_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                activity_type TEXT NOT NULL,
                activity_date DATE NOT NULL,
                description TEXT,
                crop_name TEXT,
                area REAL,
                cost REAL,
                notes TEXT,
                weather_conditions TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id)
            )
        ''')
        
        # Crop analysis history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS crop_analysis (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                image_path TEXT,
                crop_type TEXT,
                disease_detected TEXT,
                confidence_score REAL,
                recommendations TEXT,
                analysis_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id)
            )
        ''')
        
        # Weather data cache
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS weather_cache (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                location TEXT NOT NULL,
                weather_data TEXT,
                forecast_data TEXT,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Notifications table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS notifications (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                notification_type TEXT NOT NULL,
                title TEXT NOT NULL,
                message TEXT NOT NULL,
                is_read BOOLEAN DEFAULT 0,
                priority TEXT DEFAULT 'medium',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id)
            )
        ''')
        
        # Chat history
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS chat_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                farmer_id INTEGER,
                message TEXT NOT NULL,
                response TEXT NOT NULL,
                language TEXT DEFAULT 'en',
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (farmer_id) REFERENCES farmers (id)
            )
        ''')
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def create_farmer(self, farmer_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Create a new farmer account"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Check if username already exists
                cursor.execute("SELECT id FROM farmers WHERE username = ?", (farmer_data['username'],))
                if cursor.fetchone():
                    return False, "Username already exists"
                
                # Hash password
                password_hash = self.hash_password(farmer_data['password'])
                
                # Insert farmer
                cursor.execute('''
                    INSERT INTO farmers (username, password_hash, full_name, phone, email, 
                                       location, farm_size, crop_types, preferred_language)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    farmer_data['username'],
                    password_hash,
                    farmer_data['full_name'],
                    farmer_data.get('phone', ''),
                    farmer_data.get('email', ''),
                    farmer_data.get('location', ''),
                    farmer_data.get('farm_size', 0),
                    json.dumps(farmer_data.get('crop_types', [])),
                    farmer_data.get('preferred_language', 'en')
                ))
                
                conn.commit()
                return True, "Account created successfully"
                
        except Exception as e:
            return False, f"Error creating account: {str(e)}"
    
    def authenticate_farmer(self, username: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate farmer login"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                password_hash = self.hash_password(password)
                
                cursor.execute('''
                    SELECT * FROM farmers 
                    WHERE username = ? AND password_hash = ? AND is_active = 1
                ''', (username, password_hash))
                
                farmer = cursor.fetchone()
                if farmer:
                    # Update last login
                    cursor.execute('''
                        UPDATE farmers SET last_login = CURRENT_TIMESTAMP 
                        WHERE id = ?
                    ''', (farmer['id'],))
                    conn.commit()
                    
                    # Convert to dict and parse JSON fields
                    farmer_dict = dict(farmer)
                    farmer_dict['crop_types'] = json.loads(farmer_dict['crop_types'] or '[]')
                    return farmer_dict
                
                return None
                
        except Exception as e:
            print(f"Authentication error: {str(e)}")
            return None
    
    def get_farmer_by_id(self, farmer_id: int) -> Optional[Dict[str, Any]]:
        """Get farmer details by ID"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("SELECT * FROM farmers WHERE id = ?", (farmer_id,))
                farmer = cursor.fetchone()
                
                if farmer:
                    farmer_dict = dict(farmer)
                    farmer_dict['crop_types'] = json.loads(farmer_dict['crop_types'] or '[]')
                    return farmer_dict
                
                return None
                
        except Exception as e:
            print(f"Error fetching farmer: {str(e)}")
            return None
    
    def update_farmer_profile(self, farmer_id: int, update_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Update farmer profile"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Build dynamic update query
                set_clauses = []
                values = []
                
                for key, value in update_data.items():
                    if key == 'crop_types' and isinstance(value, list):
                        set_clauses.append(f"{key} = ?")
                        values.append(json.dumps(value))
                    elif key != 'password':  # Don't allow direct password updates
                        set_clauses.append(f"{key} = ?")
                        values.append(value)
                
                if set_clauses:
                    query = f"UPDATE farmers SET {', '.join(set_clauses)} WHERE id = ?"
                    values.append(farmer_id)
                    cursor.execute(query, values)
                    conn.commit()
                
                return True, "Profile updated successfully"
                
        except Exception as e:
            return False, f"Error updating profile: {str(e)}"
    
    def add_activity_log(self, farmer_id: int, activity_data: Dict[str, Any]) -> bool:
        """Add activity log entry"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO activity_logs 
                    (farmer_id, activity_type, activity_date, description, crop_name, 
                     area, cost, notes, weather_conditions)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    farmer_id,
                    activity_data['activity_type'],
                    activity_data['activity_date'],
                    activity_data.get('description', ''),
                    activity_data.get('crop_name', ''),
                    activity_data.get('area', 0),
                    activity_data.get('cost', 0),
                    activity_data.get('notes', ''),
                    activity_data.get('weather_conditions', '')
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error adding activity log: {str(e)}")
            return False
    
    def get_activity_logs(self, farmer_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get activity logs for farmer"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM activity_logs 
                    WHERE farmer_id = ? 
                    ORDER BY activity_date DESC, created_at DESC 
                    LIMIT ?
                ''', (farmer_id, limit))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            print(f"Error fetching activity logs: {str(e)}")
            return []
    
    def save_crop_analysis(self, farmer_id: int, analysis_data: Dict[str, Any]) -> bool:
        """Save crop analysis result"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO crop_analysis 
                    (farmer_id, image_path, crop_type, disease_detected, 
                     confidence_score, recommendations)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (
                    farmer_id,
                    analysis_data.get('image_path', ''),
                    analysis_data.get('crop_type', ''),
                    analysis_data.get('disease_detected', ''),
                    analysis_data.get('confidence_score', 0),
                    json.dumps(analysis_data.get('recommendations', []))
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error saving crop analysis: {str(e)}")
            return False
    
    def get_crop_analysis_history(self, farmer_id: int, limit: int = 20) -> List[Dict[str, Any]]:
        """Get crop analysis history"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM crop_analysis 
                    WHERE farmer_id = ? 
                    ORDER BY analysis_date DESC 
                    LIMIT ?
                ''', (farmer_id, limit))
                
                results = []
                for row in cursor.fetchall():
                    result_dict = dict(row)
                    result_dict['recommendations'] = json.loads(result_dict['recommendations'] or '[]')
                    results.append(result_dict)
                
                return results
                
        except Exception as e:
            print(f"Error fetching crop analysis history: {str(e)}")
            return []
    
    def cache_weather_data(self, location: str, weather_data: Dict, forecast_data: Dict) -> bool:
        """Cache weather data"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                # Delete old cache for location
                cursor.execute("DELETE FROM weather_cache WHERE location = ?", (location,))
                
                # Insert new cache
                cursor.execute('''
                    INSERT INTO weather_cache (location, weather_data, forecast_data)
                    VALUES (?, ?, ?)
                ''', (location, json.dumps(weather_data), json.dumps(forecast_data)))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error caching weather data: {str(e)}")
            return False
    
    def get_cached_weather(self, location: str, max_age_minutes: int = 60) -> Optional[Tuple[Dict, Dict]]:
        """Get cached weather data if still fresh"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cutoff_time = datetime.now() - timedelta(minutes=max_age_minutes)
                
                cursor.execute('''
                    SELECT weather_data, forecast_data FROM weather_cache 
                    WHERE location = ? AND last_updated > ?
                ''', (location, cutoff_time))
                
                result = cursor.fetchone()
                if result:
                    return (json.loads(result['weather_data']), 
                           json.loads(result['forecast_data']))
                
                return None
                
        except Exception as e:
            print(f"Error fetching cached weather: {str(e)}")
            return None
    
    def add_notification(self, farmer_id: int, notification_data: Dict[str, Any]) -> bool:
        """Add notification for farmer"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO notifications 
                    (farmer_id, notification_type, title, message, priority)
                    VALUES (?, ?, ?, ?, ?)
                ''', (
                    farmer_id,
                    notification_data['notification_type'],
                    notification_data['title'],
                    notification_data['message'],
                    notification_data.get('priority', 'medium')
                ))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error adding notification: {str(e)}")
            return False
    
    def get_unread_notifications(self, farmer_id: int) -> List[Dict[str, Any]]:
        """Get unread notifications for farmer"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM notifications 
                    WHERE farmer_id = ? AND is_read = 0 
                    ORDER BY created_at DESC
                ''', (farmer_id,))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            print(f"Error fetching notifications: {str(e)}")
            return []
    
    def mark_notification_read(self, notification_id: int) -> bool:
        """Mark notification as read"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute("UPDATE notifications SET is_read = 1 WHERE id = ?", (notification_id,))
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error marking notification as read: {str(e)}")
            return False
    
    def save_chat_history(self, farmer_id: int, message: str, response: str, language: str = 'en') -> bool:
        """Save chat conversation"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    INSERT INTO chat_history (farmer_id, message, response, language)
                    VALUES (?, ?, ?, ?)
                ''', (farmer_id, message, response, language))
                
                conn.commit()
                return True
                
        except Exception as e:
            print(f"Error saving chat history: {str(e)}")
            return False
    
    def get_chat_history(self, farmer_id: int, limit: int = 10) -> List[Dict[str, Any]]:
        """Get recent chat history"""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT * FROM chat_history 
                    WHERE farmer_id = ? 
                    ORDER BY timestamp DESC 
                    LIMIT ?
                ''', (farmer_id, limit))
                
                return [dict(row) for row in cursor.fetchall()]
                
        except Exception as e:
            print(f"Error fetching chat history: {str(e)}")
            return []

# Global database instance
db_manager = DatabaseManager()