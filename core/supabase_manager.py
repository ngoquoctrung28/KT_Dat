import requests
import json
from datetime import datetime, timedelta
import hashlib
import streamlit as st

class SupabaseManager:
    """Supabase REST API Manager for User Management (Modular approach)"""
    
    def __init__(self):
        self.url = "https://csbpnlintyiyskgdogoc.supabase.co/rest/v1/users"
        self.key = "sb_secret_fgI-uUWdhiHzyLQiSvGaog_ij9gMmPe"
        self.headers = {
            "apikey": self.key,
            "Authorization": f"Bearer {self.key}",
            "Content-Type": "application/json",
            "Prefer": "return=representation"
        }
        self.max_users = 200

    def get_user_count(self) -> int:
        """Returns the total number of users in the system"""
        try:
            params = {"select": "count", "head": "true"}
            response = requests.get(self.url, headers=self.headers, params=params)
            # PostgREST returns count in Content-Range header when head=true
            content_range = response.headers.get("Content-Range")
            if content_range:
                return int(content_range.split("/")[-1])
            
            # Fallback to normal get count
            response = requests.get(f"{self.url}?select=id", headers=self.headers)
            return len(response.json())
        except Exception as e:
            try:
                print(f"DEBUG: Error counting users: {e}")
            except:
                pass
            return 0

    def get_user(self, username):
        """Fetches a single user by username"""
        try:
            url = f"{self.url}?username=eq.{username}&limit=1"
            response = requests.get(url, headers=self.headers)
            data = response.json()
            return data[0] if data else None
        except Exception as e:
            try:
                print(f"DEBUG: get_user error: {e}")
            except:
                pass
            return None

    def create_user(self, username, password, role='user', days=30, active=False):
        """Creates a new user with expiration and limit check"""
        try:
            # 1. Check limit
            current_count = self.get_user_count()
            if current_count >= self.max_users:
                return False, "Đã đạt giới hạn 200 tài khoản"
            
            # 2. Check duplicate
            if self.get_user(username):
                return False, "Tài khoản đã tồn tại"
            
            # 3. Insert
            expires_at = (datetime.now() + timedelta(days=days)).isoformat()
            payload = {
                "username": username,
                "password": password,
                "role": role,
                "expires_at": expires_at,
                "is_active": active # Default False for self-registration
            }
            response = requests.post(self.url, headers=self.headers, data=json.dumps(payload))
            if response.status_code in [200, 201]:
                return True, "Đã đăng ký. Vui lòng chờ Admin duyệt."
            return False, f"Lỗi hệ thống: {response.status_code}"
        except Exception as e:
            return False, f"Lỗi kết nối: {str(e)}"

    def authenticate(self, username, password, current_device_id):
        """Main authentication flow with device locking and expiration check"""
        # Special case for hardcoded admin
        if username == "admin92005" and password == "@92005@":
            return {"role": "admin", "status": "ok", "user": username}

        user = self.get_user(username)
        if not user or user.get('password') != password:
            return {"status": "error", "message": "Sai tài khoản hoặc mật khẩu"}
        
        # 1. Check Active & Pending
        if not user.get('is_active', True):
            if not user.get('last_login'):
                return {"status": "error", "message": "🕒 Tài khoản đang chờ Admin phê duyệt."}
            return {"status": "error", "message": "🔒 Tài khoản đang bị khóa. Liên hệ Admin để gia hạn."}
        
        # 2. Check Expiration
        expires_at_str = user.get('expires_at')
        if expires_at_str:
            try:
                expires_at = datetime.fromisoformat(expires_at_str.replace('Z', '+00:00'))
                if datetime.now().astimezone() > expires_at.astimezone():
                    self.update_user(username, {"is_active": False})
                    return {"status": "error", "message": "Tài khoản đã hết hạn, liên hệ Admin để gia hạn."}
            except Exception: pass
        
        # 3. Strict Device Locking (SaaS Style)
        stored_device_id = user.get('device_id')
        if not stored_device_id:
            # First login: Lock to this device
            self.update_user(username, {"device_id": current_device_id})
        elif stored_device_id != current_device_id:
            # Violation detected: Log and reject
            self.log_violation(username, current_device_id)
            return {"status": "error", "message": "⚠️ Tài khoản này đã được đăng ký cho thiết bị khác. Không thể truy cập đa thiết bị!"}
        
        # 4. Success
        self.update_user(username, {"last_login": datetime.now().isoformat()})
        return {"role": user.get('role', 'user'), "status": "ok", "user": username}

    def check_session_integrity(self, username, current_device_id):
        """Middleware check: ensure user is still active and device matches (Runs every rerun)"""
        if username == "admin92005": return True, "ok"
        
        user = self.get_user(username)
        if not user: return False, "Session lost"
        
        if not user.get('is_active'):
            return False, "🔒 Tài khoản đã bị khóa hoặc hết hạn."
            
        if user.get('device_id') != current_device_id:
            self.log_violation(username, current_device_id)
            return False, "⚠️ Cảnh báo: Tài khoản đang được truy cập trên thiết bị khác!"
            
        return True, "ok"

    def log_violation(self, username, suspicious_device_id):
        """Logs unauthorized device attempts"""
        try:
            timestamp = datetime.now().strftime("%d/%m/%Y %H:%M")
            violation = f"[{timestamp}] Phát hiện đăng nhập lạ: {suspicious_device_id[:12]}"
            # Fetch current log
            user = self.get_user(username)
            current_log = user.get('violation_log') or ""
            new_log = f"{violation}\n{current_log}"[:500] # Cap 500 chars
            self.update_user(username, {"violation_log": new_log})
        except: pass

    def update_expiration(self, username, delta_days=30):
        """Admin logic: Add or subtract days from expiry"""
        user = self.get_user(username)
        if not user: return False
        
        current_exp = user.get('expires_at')
        if current_exp:
            base_date = datetime.fromisoformat(current_exp.replace('Z', '+00:00'))
            if base_date.astimezone() < datetime.now().astimezone():
                base_date = datetime.now() # Start from now if already expired
        else:
            base_date = datetime.now()
            
        new_exp = (base_date + timedelta(days=delta_days)).isoformat()
        return self.update_user(username, {"expires_at": new_exp, "is_active": True})

    def update_user(self, username, data):
        """Updates user fields in Supabase"""
        try:
            url = f"{self.url}?username=eq.{username}"
            response = requests.patch(url, headers=self.headers, data=json.dumps(data))
            return response.status_code in [200, 204]
        except Exception: return False

    def get_all_users(self):
        """Returns all users for admin dashboard"""
        try:
            response = requests.get(f"{self.url}?order=created_at.desc", headers=self.headers)
            res_data = response.json()
            return res_data if isinstance(res_data, list) else []
        except: return []

    def delete_user(self, username, manual_confirm=False):
        """
        Deletes account - Hardened with manual confirmation requirement.
        Ensures accounts are NEVER deleted automatically by the system.
        """
        if not manual_confirm:
            return False
            
        try:
            url = f"{self.url}?username=eq.{username}"
            resp = requests.delete(url, headers=self.headers)
            return resp.status_code in [200, 204]
        except: return False

    @staticmethod
    def generate_device_id(user_agent, ip):
        """Generates a unique hash for the device"""
        data = f"{user_agent}|{ip}"
        return hashlib.sha256(data.encode()).hexdigest()

def get_current_device_info():
    """Extracts UA and IP from Streamlit context"""
    try:
        if hasattr(st, "context"):
            headers = st.context.headers
            ua = headers.get("User-Agent", "unknown-ua")
            ip = headers.get("X-Forwarded-For", "").split(",")[0] or headers.get("Remote-Addr", "unknown-ip")
        else: # Legacy/Local fallback
            ua, ip = "local-ua", "local-ip"
        return ua, ip
    except: return "hidden-ua", "hidden-ip"

# --- INITIALIZE GLOBAL SUPABASE INSTANCE ---
db_supabase = SupabaseManager()
