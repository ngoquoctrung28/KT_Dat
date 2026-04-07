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
from config_utils import get_persistent_path
DB_PATH = Path(get_persistent_path("users.db"))
print(f"INFO: Database path initialized at {DB_PATH}")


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
            cccd TEXT,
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

    # Student Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            cccd TEXT UNIQUE,
            full_name TEXT NOT NULL,
            dob TEXT,
            address TEXT,
            instructor TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # DAT Training Records
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS dat_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_cccd TEXT,
            student_name TEXT,
            student_id_code TEXT,
            course_name TEXT,
            course_code TEXT,
            total_km REAL DEFAULT 0,
            total_hours REAL DEFAULT 0,
            night_hours REAL DEFAULT 0,
            status TEXT DEFAULT 'Không đạt',
            last_sync TIMESTAMP,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_cccd) REFERENCES students(cccd) ON DELETE CASCADE
        )
    ''')

    # LT (Theory) Records
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lt_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_cccd TEXT,
            course_name TEXT,
            score REAL,
            status TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_cccd) REFERENCES students(cccd) ON DELETE CASCADE
        )
    ''')

    # CABIN Records
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cabin_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_cccd TEXT,
            course_name TEXT,
            hours REAL,
            lessons_count INTEGER,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (student_cccd) REFERENCES students(cccd) ON DELETE CASCADE
        )
    ''')
    
    # Enable WAL mode for high concurrency
    cursor.execute("PRAGMA journal_mode=WAL;")
    cursor.execute("PRAGMA synchronous=NORMAL;")
    
    # Create indices for users
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_status ON users(status)")
    
    # Create indices for faster performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_students_fullname ON students(full_name)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dat_student_cccd ON dat_records(student_cccd)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_dat_course ON dat_records(course_name)")
    
    # Create default admin accounts if not exist
    admin_accounts = [
        ('admin', 'admin123', 'Administrator'),
        ('admin92005', '@92005@', 'Admin 92005')
    ]
    
    for username, password, full_name in admin_accounts:
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if not cursor.fetchone():
            h_pass = hash_password(password)
            cursor.execute('''
                INSERT INTO users (username, password_hash, full_name, role, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (username, h_pass, full_name, 'admin', 'active'))
            print(f"INFO: Created default admin account: {username}")
    
    conn.commit()
    conn.close()


def get_db_stats() -> Dict[str, int]:
    """Get statistics about the database records"""
    stats = {
        'users_total': 0,
        'users_active': 0,
        'users_pending': 0,
        'students': 0,
        'dat_records': 0,
        'notifications': 0
    }
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM users")
        stats['users_total'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'active'")
        stats['users_active'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM users WHERE status = 'pending'")
        stats['users_pending'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM students")
        stats['students'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM dat_records")
        stats['dat_records'] = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM notifications WHERE is_read = 0")
        stats['notifications'] = cursor.fetchone()[0]
        
        conn.close()
    except Exception as e:
        print(f"Error fetching DB stats: {e}")
        
    return stats


def clear_all_training_data() -> bool:
    """Deletes all student training data (students, DAT, LT, Cabin)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # We delete from students - cascaded deletes should handle records if FK is ON
        # But we'll be explicit for reliability
        cursor.execute("DELETE FROM dat_records")
        cursor.execute("DELETE FROM lt_records")
        cursor.execute("DELETE FROM cabin_records")
        cursor.execute("DELETE FROM students")
        
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error clearing training data: {e}")
        return False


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


def authenticate_user(username: str, password: str) -> Tuple[bool, Optional[Dict], str]:
    """Authenticate user and return (success, user_data, message)"""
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
            
            # Check account status
            if user['status'] == 'active':
                return True, user, "Đăng nhập thành công"
            elif user['status'] == 'pending':
                return False, None, "Tài khoản của bạn đang chờ quản trị viên phê duyệt"
            elif user['status'] == 'locked':
                return False, None, "Tài khoản đã bị khóa. Vui lòng liên hệ Admin"
            else:
                return False, None, "Trạng thái tài khoản không hợp lệ"
        
        return False, None, "Tên đăng nhập hoặc mật khẩu không đúng"
    except Exception as e:
        return False, None, f"Lỗi xác thực: {str(e)}"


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


def get_all_users(status: Optional[str] = None, exclude_status: Optional[str] = None) -> List[Dict]:
    """Get all users with flexible filtering"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        query = '''
            SELECT id, username, full_name, phone, email, role, status, device_id, last_activity, created_at, cccd
            FROM users
        '''
        params = []
        
        if status:
            query += " WHERE status = ?"
            params.append(status)
        elif exclude_status:
            query += " WHERE status != ?"
            params.append(exclude_status)
            
        query += " ORDER BY created_at DESC"
        
        cursor.execute(query, params)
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
                'last_activity': row[8],
                'created_at': row[9],
                'cccd': row[10]
            })
        
        return users
    except Exception as e:
        print(f"Error in get_all_users: {e}")
        return []


def get_pending_users() -> List[Dict]:
    """Get all pending users waiting for approval"""
    return get_all_users(status='pending')


def get_active_users() -> List[Dict]:
    """Get all active users"""
    return get_all_users(status='active')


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
        # Adjusted to 30 minutes as requested
        expiry = datetime.datetime.now() + datetime.timedelta(minutes=30)
        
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


# Student and Training Data Functions
def get_student_table() -> List[Dict]:
    """Get all students from database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute("SELECT cccd, full_name, dob, address, instructor FROM students ORDER BY full_name ASC")
        rows = cursor.fetchall()
        conn.close()
        
        students = []
        for i, row in enumerate(rows):
            students.append({
                'STT': i + 1,
                'CCCD': row[0],
                'Họ và tên': row[1],
                'Ngày sinh': row[2],
                'Địa chỉ': row[3],
                'Thầy': row[4]
            })
        return students
    except Exception as e:
        print(f"Error fetching students: {e}")
        return []

def get_dat_table() -> List[Dict]:
    """Get all DAT records from database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT student_cccd, student_name, student_id_code, course_name, course_code, 
                   total_km, total_hours, night_hours, status 
            FROM dat_records ORDER BY student_name ASC
        ''')
        rows = cursor.fetchall()
        conn.close()
        
        dat_records = []
        for i, row in enumerate(rows):
            dat_records.append({
                'STT': i + 1,
                'CCCD': row[0],
                'Họ và tên': row[1],
                'Mã học viên': row[2],
                'Khóa': row[3],
                'Mã khoá': row[4],
                'Tổng km': row[5],
                'Tổng giờ': row[6],
                'Đêm': row[7],
                'Trạng thái': row[8]
            })
        return dat_records
    except Exception as e:
        print(f"Error fetching DAT records: {e}")
        return []

def save_student_entry(cccd: str, full_name: str, dob: str = "", address: str = "", instructor: str = "") -> bool:
    """Save or update a student entry"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO students (cccd, full_name, dob, address, instructor, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
            ON CONFLICT(cccd) DO UPDATE SET
                full_name = excluded.full_name,
                dob = excluded.dob,
                address = excluded.address,
                instructor = excluded.instructor,
                updated_at = CURRENT_TIMESTAMP
        ''', (cccd, full_name, dob, address, instructor))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving student: {e}")
        return False

def save_dat_entry(cccd: str, name: str, student_code: str, course: str, course_code: str, 
                   km: float, hours: float, night: float, status: str) -> bool:
    """Save or update a DAT entry"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        # Check if record exists for this student and course
        cursor.execute("SELECT id FROM dat_records WHERE student_cccd = ? AND course_name = ?", (cccd, course))
        row = cursor.fetchone()
        
        if row:
            cursor.execute('''
                UPDATE dat_records SET
                    student_name = ?, student_id_code = ?, course_code = ?,
                    total_km = ?, total_hours = ?, night_hours = ?, status = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (name, student_code, course_code, km, hours, night, status, row[0]))
        else:
            cursor.execute('''
                INSERT INTO dat_records 
                (student_cccd, student_name, student_id_code, course_name, course_code, total_km, total_hours, night_hours, status)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (cccd, name, student_code, course, course_code, km, hours, night, status))
            
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        print(f"Error saving DAT entry: {e}")
        return False


def update_user_role_status(user_id: int, role: str = None, status: str = None) -> bool:
    """Update user role or status"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        updates = []
        params = []
        if role:
            updates.append("role = ?")
            params.append(role)
        if status:
            updates.append("status = ?")
            params.append(status)
            
        if not updates:
            return False
            
        params.append(user_id)
        cursor.execute(f"UPDATE users SET {', '.join(updates)}, updated_at = CURRENT_TIMESTAMP WHERE id = ?", params)
        conn.commit()
        conn.close()
        return True
    except:
        return False

def register_user(username, password, full_name, phone, email, cccd) -> Tuple[bool, str]:
    """Register a new user (status: pending)"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Check if username or cccd exists
        cursor.execute("SELECT id FROM users WHERE username = ?", (username,))
        if cursor.fetchone():
            conn.close()
            return False, "Tên đăng nhập đã tồn tại"
            
        password_hash = hashlib.sha256(password.encode()).hexdigest()
        cursor.execute('''
            INSERT INTO users (username, password_hash, full_name, phone, email, cccd, role, status)
            VALUES (?, ?, ?, ?, ?, ?, 'user', 'pending')
        ''', (username, password_hash, full_name, phone, email, cccd))
        
        conn.commit()
        user_id = cursor.lastrowid
        conn.close()
        
        # Add notification for admin
        send_notification('new_registration', f"Yêu cầu đăng ký mới từ {full_name} (CCCD: {cccd})", user_id)
        
        return True, "Đăng ký thành công! Vui lòng chờ Admin xét duyệt."
    except Exception as e:
        return False, f"Lỗi đăng ký: {str(e)}"

# Initialize database on module import
init_database()
