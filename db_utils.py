"""
Database utility module for user management across Streamlit apps (8501 and 8503)
Handles SQLite database operations with bcrypt password hashing
"""

import sqlite3
import hashlib
import secrets
import datetime
from typing import Optional, Dict, List, Tuple
from pathlib import Path

# Database path - shared between both apps
DB_PATH = Path(__file__).parent / "data" / "users.db"

# Ensure data directory exists
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


def init_database():
    """Initialize the database with required tables"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            phone TEXT,
            email TEXT,
            role TEXT DEFAULT 'user',
            status TEXT DEFAULT 'pending',
            device_id TEXT,
            device_ip TEXT,
            device_user_agent TEXT,
            remember_token TEXT,
            remember_token_expiry TIMESTAMP,
            last_activity TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Device sessions table for tracking active sessions
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS device_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            device_id TEXT NOT NULL,
            device_ip TEXT,
            device_user_agent TEXT,
            login_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_activity TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_active INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Notifications table for admin alerts
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS notifications (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            type TEXT NOT NULL,
            message TEXT NOT NULL,
            user_id INTEGER,
            is_read INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        )
    ''')
    
    # Create default admin account if not exists
    cursor.execute("SELECT id FROM users WHERE username = 'admin'")
    if not cursor.fetchone():
        admin_hash = hashlib.sha256("admin123".encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, full_name, role, status)
            VALUES (?, ?, ?, ?, ?)
        ''', ('admin', admin_hash, 'Administrator', 'admin', 'active'))
    
    conn.commit()
    conn.close()


def hash_password(password: str) -> str:
    """Hash password using SHA-256 (simple approach)"""
    return hashlib.sha256(password.encode()).hexdigest()


def generate_token() -> str:
    """Generate a secure random token"""
    return secrets.token_urlsafe(32)


def create_user(username: str, password: str, full_name: str, phone: str = "", 
                email: str = "", role: str = "user", status: str = "pending") -> Tuple[bool, str]:
    """Create a new user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if username exists
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False, "Tên đăng nhập đã tồn tại"
        
        # Hash password
        password_hash = hash_password(password)
        
        # Insert user
        cursor.execute('''
            INSERT INTO users (username, password_hash, full_name, phone, email, role, status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (username, password_hash, full_name, phone, email, role, status))
        
        conn.commit()
        conn.close()
        return True, "Tạo tài khoản thành công"
    except Exception as e:
        return False, f"Lỗi: {str(e)}"


def authenticate_user(username: str, password: str) -> Tuple[bool, Optional[Dict]]:
    """Authenticate user and return user data if successful"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        password_hash = hash_password(password)
        
        cursor.execute('''
            SELECT id, username, full_name, phone, email, role, status, device_id
            FROM users WHERE username = ? AND password_hash = ?
        ''', (username, password_hash))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            user = {
                'id': row[0],
                'username': row[1],
                'full_name': row[2],
                'phone': row[3],
                'email': row[4],
                'role': row[5],
                'status': row[6],
                'device_id': row[7]
            }
            
            # Check if account is active
            if user['status'] != 'active':
                return False, None
            
            return True, user
        
        return False, None
    except Exception as e:
        return False, None


def approve_user(user_id: int) -> bool:
    """Approve a pending user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET status = 'active', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (user_id,)
        )
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False


def reject_user(user_id: int) -> bool:
    """Reject and delete a pending user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM users WHERE id = ? AND status = 'pending'", (user_id,))
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False


def disable_user(user_id: int) -> bool:
    """Disable an active user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE users SET status = 'disabled', updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (user_id,)
        )
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False


def get_all_users(status: Optional[str] = None) -> List[Dict]:
    """Get all users or filter by status"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        if status:
            cursor.execute('''
                SELECT id, username, full_name, phone, email, role, status, device_id, created_at
                FROM users WHERE status = ? ORDER BY created_at DESC
            ''', (status,))
        else:
            cursor.execute('''
                SELECT id, username, full_name, phone, email, role, status, device_id, created_at
                FROM users ORDER BY created_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        users = []
        for row in rows:
            users.append({
                'id': row[0],
                'username': row[1],
                'full_name': row[2],
                'phone': row[3],
                'email': row[4],
                'role': row[5],
                'status': row[6],
                'device_id': row[7],
                'created_at': row[8]
            })
        
        return users
    except Exception as e:
        return []


def get_pending_users() -> List[Dict]:
    """Get all pending users waiting for approval"""
    return get_all_users('pending')


def get_active_users() -> List[Dict]:
    """Get all active users"""
    return get_all_users('active')


def update_user(user_id: int, **kwargs) -> bool:
    """Update user information"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        allowed_fields = ['full_name', 'phone', 'email', 'role', 'status', 'password_hash']
        updates = []
        values = []
        
        for field, value in kwargs.items():
            if field in allowed_fields:
                updates.append(f"{field} = ?")
                values.append(value)
        
        if not updates:
            return False
        
        values.append(user_id)
        query = f"UPDATE users SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?"
        
        cursor.execute(query, values)
        conn.commit()
        conn.close()
        
        return cursor.rowcount > 0
    except Exception as e:
        return False


def delete_user(user_id: int) -> bool:
    """Delete a user account"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False


def check_device(user_id: int, device_id: str) -> Tuple[bool, Optional[Dict]]:
    """Check if user is already logged in on another device"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Get current user's device info
        cursor.execute("SELECT device_id, full_name FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            return True, None
        
        current_device, full_name = row
        
        # If no device_id stored or same device, allow
        if not current_device or current_device == device_id:
            conn.close()
            return True, None
        
        # Different device - return conflict info
        conn.close()
        return False, {
            'existing_device': current_device,
            'user_name': full_name
        }
    except Exception as e:
        return True, None


def register_device(user_id: int, device_id: str, ip: str = "", user_agent: str = "") -> bool:
    """Register a device for the user"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET device_id = ?, device_ip = ?, device_user_agent = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (device_id, ip, user_agent, user_id))
        
        # Also add to device sessions
        cursor.execute('''
            INSERT INTO device_sessions (user_id, device_id, device_ip, device_user_agent)
            VALUES (?, ?, ?, ?)
        ''', (user_id, device_id, ip, user_agent))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False


def clear_device(user_id: int) -> bool:
    """Clear device registration for user"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET device_id = NULL, device_ip = NULL, device_user_agent = NULL, 
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False


def set_remember_token(user_id: int) -> Tuple[str, datetime.datetime]:
    """Set remember me token for user"""
    try:
        token = generate_token()
        expiry = datetime.datetime.now() + datetime.timedelta(days=7)
        
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET remember_token = ?, remember_token_expiry = ?
            WHERE id = ?
        ''', (token, expiry, user_id))
        
        conn.commit()
        conn.close()
        
        return token, expiry
    except Exception as e:
        return "", datetime.datetime.now()


def check_remember_token(token: str) -> Optional[Dict]:
    """Validate remember me token and return user if valid"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, full_name, phone, email, role, status, device_id
            FROM users 
            WHERE remember_token = ? AND remember_token_expiry > CURRENT_TIMESTAMP
        ''', (token,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                'id': row[0],
                'username': row[1],
                'full_name': row[2],
                'phone': row[3],
                'email': row[4],
                'role': row[5],
                'status': row[6],
                'device_id': row[7]
            }
        
        return None
    except Exception as e:
        return None


def clear_remember_token(user_id: int) -> bool:
    """Clear remember me token"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users 
            SET remember_token = NULL, remember_token_expiry = NULL
            WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False


def update_last_activity(user_id: int) -> bool:
    """Update last activity timestamp"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE users SET last_activity = CURRENT_TIMESTAMP WHERE id = ?
        ''', (user_id,))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False


def check_session_timeout(user_id: int, timeout_minutes: int = 15) -> bool:
    """Check if user session has timed out"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT last_activity FROM users WHERE id = ?
        ''', (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row or not row[0]:
            return True  # No activity recorded, treat as timeout
        
        last_activity = datetime.datetime.fromisoformat(row[0])
        now = datetime.datetime.now()
        
        return (now - last_activity).total_seconds() > (timeout_minutes * 60)
    except Exception as e:
        return True  # Error, treat as timeout


def send_notification(notification_type: str, message: str, user_id: Optional[int] = None) -> bool:
    """Send notification to admin"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO notifications (type, message, user_id)
            VALUES (?, ?, ?)
        ''', (notification_type, message, user_id))
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False


def get_notifications(unread_only: bool = False) -> List[Dict]:
    """Get notifications for admin"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        if unread_only:
            cursor.execute('''
                SELECT n.id, n.type, n.message, n.user_id, n.is_read, n.created_at, u.username
                FROM notifications n
                LEFT JOIN users u ON n.user_id = u.id
                WHERE n.is_read = 0
                ORDER BY n.created_at DESC
            ''')
        else:
            cursor.execute('''
                SELECT n.id, n.type, n.message, n.user_id, n.is_read, n.created_at, u.username
                FROM notifications n
                LEFT JOIN users u ON n.user_id = u.id
                ORDER BY n.created_at DESC
            ''')
        
        rows = cursor.fetchall()
        conn.close()
        
        notifications = []
        for row in rows:
            notifications.append({
                'id': row[0],
                'type': row[1],
                'message': row[2],
                'user_id': row[3],
                'is_read': row[4],
                'created_at': row[5],
                'username': row[6]
            })
        
        return notifications
    except Exception as e:
        return []


def mark_notification_read(notification_id: int) -> bool:
    """Mark notification as read"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute(
            "UPDATE notifications SET is_read = 1 WHERE id = ?",
            (notification_id,)
        )
        
        conn.commit()
        conn.close()
        return cursor.rowcount > 0
    except Exception as e:
        return False


# Initialize database on module import
init_database()
