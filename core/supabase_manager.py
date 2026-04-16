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

    @st.cache_data(ttl=60)
    def get_user_count(_self) -> int:
        """Returns the total number of users in the system (Cached for 60s)"""
        try:
            params = {"select": "count", "head": "true"}
            response = requests.get(_self.url, headers=_self.headers, params=params, timeout=8)
            # PostgREST returns count in Content-Range header when head=true
            content_range = response.headers.get("Content-Range")
            if content_range:
                return int(content_range.split("/")[-1])
            
            # Fallback to normal get count
            response = requests.get(f"{_self.url}?select=id", headers=_self.headers, timeout=8)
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
            response = requests.get(url, headers=self.headers, timeout=8)
            data = response.json()
            return data[0] if data else None
        except Exception as e:
            try:
                print(f"DEBUG: get_user error: {e}")
            except:
                pass
            return None

    def create_user(self, username, password, cccd=None, full_name=None, phone=None, role='user', days=30, active=False):
        """Creates a new user with CCCD and full name linkage, with fallback for old DB schemas"""
        try:
            # 1. Check limit
            current_count = self.get_user_count()
            if current_count >= self.max_users:
                return False, "Đã đạt giới hạn 200 tài khoản"
            
            # 2. Check duplicate
            if self.get_user(username):
                return False, "Tài khoản đã tồn tại"
            
            # 3. Insert (Force GMT+7)
            vietnam_now = datetime.utcnow() + timedelta(hours=7)
            expires_at = (vietnam_now + timedelta(days=days)).isoformat()
            created_at = vietnam_now.isoformat()
            
            # Payload đầy đủ (mặc định)
            payload = {
                "username": username,
                "password": password,
                "cccd": cccd,
                "full_name_real": full_name,
                "phone": phone,
                "role": role,
                "expires_at": expires_at,
                "created_at": created_at,
                "is_active": active # Default False for self-registration
            }
            response = requests.post(self.url, headers=self.headers, data=json.dumps(payload), timeout=8)
            
            if response.status_code in [200, 201]:
                return True, "Đã đăng ký. Vui lòng chờ Admin duyệt."
            
            # Nếu có lỗi, kiểm tra chi tiết lỗi 400
            try:
                error_data = response.json()
                # FALLBACK: Nếu thiếu cột trên Supabase (vd: cccd), thử lại với payload cơ sở
                if error_data.get('code') == 'PGRST204':
                    fallback_payload = {
                        "username": username,
                        "password": password,
                        "role": role,
                        "expires_at": expires_at,
                        "created_at": created_at,
                        "is_active": active
                    }
                    fallback_response = requests.post(self.url, headers=self.headers, data=json.dumps(fallback_payload), timeout=8)
                    if fallback_response.status_code in [200, 201]:
                        return True, "Đã đăng ký thành công (Chế độ Cơ Bản do DB chưa được cập nhật cột CCCD/Phone). Vui lòng chờ duyệt."
                    
                    return False, f"Lỗi DB (Đã thử Fallback nhưng vẫn thất bại): {error_data.get('message')}. Hãy cập nhật bảng users."
                
                error_detail = response.text
            except:
                error_detail = response.text
                
            return False, f"Lỗi hệ thống: {response.status_code} - {error_detail}"
        except Exception as e:
            return False, f"Lỗi kết nối: {str(e)}"

    def authenticate(self, username, password, current_device_id, ip="unknown"):
        """Main authentication flow with device locking, expiration check, and conflict detection"""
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
                vietnam_now = datetime.utcnow() + timedelta(hours=7)
                if vietnam_now.astimezone() > expires_at.astimezone():
                    self.update_user(username, {"is_active": False})
                    return {"status": "error", "message": "Tài khoản đã hết hạn, liên hệ Admin để gia hạn."}
            except Exception: pass
        
        # 3. Strict Device Locking (Armor-Integrity Edition)
        stored_device_id = user.get('device_id')
        
        # Detect Conflict
        if stored_device_id and not stored_device_id.startswith("FORCE_LOGOUT") and stored_device_id != current_device_id:
            # Multi-device attempt detected!
            # 1. Signalling forced logout for Device A
            self.update_user(username, {"device_id": f"FORCE_LOGOUT_{current_device_id}"})
            # 2. Log violation for Admin (optimized by passing user log)
            self.log_violation(username, current_device_id, ip, "Cảnh báo: Đăng nhập từ thiết bị lạ. Đã kích hoạt lệnh Đăng xuất kép.", existing_log=user.get('violation_log'))
            return {
                "status": "conflict", 
                "message": "⚠️ Tài khoản này đang đăng nhập ở thiết bị khác. Hệ thống đã đăng xuất cả 2 thiết bị để bảo mật. Vui lòng đăng nhập lại để xác nhận thiết bị này."
            }
        
        # 4. Success / First Login / Conflict Resolved
        # If it was a FORCE_LOGOUT signal, we clear it and set the new ID
        final_device_id = current_device_id
        # Force GMT+7 for Last Login
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        self.update_user(username, {
            "device_id": final_device_id,
            "last_login": vietnam_now.isoformat()
        })
        
        # Log successful login with IP (optimized)
        self.log_violation(username, current_device_id, ip, "Truy cập hợp lệ.", existing_log=user.get('violation_log'))
        
        return {"role": user.get('role', 'user'), "status": "ok", "user": username}

    def check_session_integrity(self, username, current_device_id):
        """Middleware check: ensures user is active, device matches, and detects forced logout signals"""
        if username == "admin92005": return True, "ok"
        
        user = self.get_user(username)
        if not user: return False, "Session lost"
        
        if not user.get('is_active'):
            return False, "🔒 Tài khoản đã bị khóa hoặc hết hạn."
            
        stored_id = user.get('device_id')
        
        # Detect Forced Logout Signal (Triggered by Device B login)
        if stored_id and stored_id.startswith("FORCE_LOGOUT"):
            # If we are the old device, we get kicked out. 
            # We also clear the flag to signal we are out.
            self.update_user(username, {"device_id": None})
            return False, "⚠️ Cảnh báo: Tài khoản của bạn vừa đăng nhập ở thiết bị khác. Bạn đã bị đăng xuất để bảo mật."

        if stored_id != current_device_id:
            return False, "⚠️ Cảnh báo: Tài khoản đang được truy cập trên thiết bị khác!"
            
        return True, "ok"

    def log_violation(self, username, device_id, ip="unknown", custom_msg=None, existing_log=None):
        """Logs security events and IP history with Vietnam Timezone - Optimized to reduce requests"""
        try:
            vietnam_now = datetime.utcnow() + timedelta(hours=7)
            timestamp = vietnam_now.strftime("%H:%M %d/%m/%Y")
            msg = custom_msg or f"Phát hiện đăng nhập lạ: {device_id[:8]}"
            log_entry = f"[{timestamp}] IP: {ip} | {msg}"
            
            # Fetch current log ONLY if not provided
            current_log = existing_log
            if current_log is None:
                user = self.get_user(username)
                current_log = user.get('violation_log') or ""
            
            # Keep only the last 10 entries to stay within 500 chars
            entries = ([log_entry] + current_log.split("\n"))[:10]
            new_log = "\n".join(entries)
            self.update_user(username, {"violation_log": new_log})
        except: pass

    def update_expiration(self, username, delta_days=30):
        """Admin logic: Add or subtract days from expiry"""
        user = self.get_user(username)
        if not user: return False
        
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        current_exp = user.get('expires_at')
        if current_exp:
            base_date = datetime.fromisoformat(current_exp.replace('Z', '+00:00'))
            if base_date.astimezone() < vietnam_now.astimezone():
                base_date = vietnam_now # Start from now if already expired
        else:
            base_date = vietnam_now
            
        new_exp = (base_date + timedelta(days=delta_days)).isoformat()
        return self.update_user(username, {"expires_at": new_exp, "is_active": True})

    def update_user(self, username, data):
        """Updates user fields in Supabase"""
        try:
            url = f"{self.url}?username=eq.{username}"
            response = requests.patch(url, headers=self.headers, data=json.dumps(data), timeout=8)
            return response.status_code in [200, 204]
        except Exception: return False

    def get_all_users(self):
        """Returns all users for admin dashboard"""
        try:
            response = requests.get(f"{self.url}?order=created_at.desc", headers=self.headers, timeout=8)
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
            resp = requests.delete(url, headers=self.headers, timeout=8)
            return resp.status_code in [200, 204]
        except: return False

    def update_student_cache(self, username, metrics_data):
        """Stores student DAT results in Supabase for instant retrieval (Middle-ware DB)"""
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        data = {
            "metrics_cache": metrics_data, # This is a JSON blob
            "last_cache_update": vietnam_now.isoformat()
        }
        return self.update_user(username, data)

    def get_users_for_sync(self):
        """Returns list of active users with a valid CCCD for synchronization"""
        try:
            url = f"{self.url}?is_active=eq.true&cccd=not.is.null"
            response = requests.get(url, headers=self.headers, timeout=8)
            return [u for u in response.json() if u.get('cccd')]
        except: return []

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
