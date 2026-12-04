import pymongo
from datetime import datetime, timedelta, timezone
import hashlib
import secrets
import streamlit as st
from core.dat_permissions import is_admin_user, normalize_dat_permissions

class MongoManager:
    """MongoDB API Manager for User Management (Modular approach)"""
    
    def __init__(self):
        # NOTE: Đã sửa lại password cho đúng chuẩn URL Encoding (thay @ bằng %40 và bỏ dấu < >)
        self.uri = "mongodb+srv://trungquoc24_db_user:Trung%402407@cluster0.fzkflz0.mongodb.net/?appName=Cluster0&retryWrites=true&w=majority"
        try:
            self.client = pymongo.MongoClient(self.uri, serverSelectionTimeoutMS=5000)
            self.db = self.client["ktdat"]  # Tên database mặc định
            self.users = self.db["users"]   # Collection
            self.auth_sessions = self.db["auth_sessions"]
        except Exception as e:
            print(f"MongoDB Connection Error: {e}")
        self.max_users = 200

    @st.cache_data(ttl=60)
    def get_user_count(_self) -> int:
        """Returns the total number of users in the system (Cached for 60s)"""
        try:
            return _self.users.count_documents({})
        except Exception as e:
            try:
                print(f"DEBUG: Error counting users: {e}")
            except:
                pass
            return 0

    def get_user(self, username):
        """Fetches a single user by username"""
        try:
            user = self.users.find_one({"username": username})
            if user:
                user["_id"] = str(user["_id"]) # Convert ObjectId to string for JSON serialization
            return user
        except Exception as e:
            try:
                print(f"DEBUG: get_user error: {e}")
            except:
                pass
            return None

    def get_dat_permissions(self, username):
        """Return center permissions without changing legacy user defaults."""
        user = self.get_user(username)
        if user is None:
            return {"can_tho": False, "tay_do": False}
        if is_admin_user(user, username):
            return {"can_tho": True, "tay_do": True}
        return normalize_dat_permissions(user)

    def has_dat_permission(self, username, center_id):
        return bool(self.get_dat_permissions(username).get(center_id, False))

    def update_dat_permissions(self, username, can_tho, tay_do):
        """Update only the nested DAT permission fields."""
        return self.update_user(
            username,
            {
                "dat_permissions.can_tho": bool(can_tho),
                "dat_permissions.tay_do": bool(tay_do),
            },
        )

    def create_user(self, username, password, cccd=None, full_name=None, phone=None, role='user', days=30, active=False):
        """Creates a new user"""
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
            
            payload = {
                "username": username,
                "password": password,
                "cccd": cccd,
                "full_name_real": full_name,
                "phone": phone,
                "role": role,
                "expires_at": expires_at,
                "created_at": created_at,
                "is_active": active,
                "dat_permissions": {
                    "can_tho": True,
                    "tay_do": False,
                },
            }
            
            self.users.insert_one(payload)
            return True, "Đã đăng ký. Vui lòng chờ Admin duyệt."
            
        except Exception as e:
            return False, f"Lỗi kết nối: {str(e)}"

    def authenticate(self, username, password, current_device_id, ip="unknown"):
        """Main authentication flow"""
        if username == "admin92005" and password == "@92005@":
            return self._activate_login_session(username, "admin")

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
        
        # 3. Success
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        self.update_user(username, {
            "last_login": vietnam_now.isoformat()
        })
        self.log_violation(username, current_device_id, ip, "Truy cập hợp lệ.", existing_log=user.get('violation_log'))
        return self._activate_login_session(username, user.get('role', 'user'))

    def _activate_login_session(self, username, role):
        session_id = secrets.token_urlsafe(32)
        self.auth_sessions.update_one(
            {"username": username},
            {
                "$set": {
                    "username": username,
                    "role": role,
                    "session_id": session_id,
                    "created_at": datetime.utcnow(),
                }
            },
            upsert=True,
        )
        return {"role": role, "status": "ok", "user": username, "session_id": session_id}

    def restore_login_session(self, session_id, max_age=timedelta(minutes=30)):
        """Restore a browser session after Streamlit creates a new session.

        Streamlit's in-memory ``session_state`` is lost on a page refresh, so
        the browser cookie only carries the random session id.  The identity,
        role and age are resolved and checked here against MongoDB.
        """
        if not session_id:
            return None
        try:
            session = self.auth_sessions.find_one({"session_id": session_id})
            if not session:
                return None

            created_at = session.get("created_at")
            if not isinstance(created_at, datetime):
                return None
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            if datetime.now(timezone.utc) - created_at >= max_age:
                self.auth_sessions.delete_one({"session_id": session_id})
                return None

            username = session.get("username")
            valid, _ = self.check_session_integrity(username, "", session_id)
            if not valid:
                return None
            return {
                "user": username,
                "role": session.get("role", "user"),
                "session_id": session_id,
                "started_at": created_at,
            }
        except Exception:
            return None

    def check_session_integrity(self, username, current_device_id, session_id=None):
        if session_id:
            session = self.auth_sessions.find_one(
                {"username": username},
                {"session_id": 1, "created_at": 1},
            )
            if not session or session.get("session_id") != session_id:
                return False, ""
            created_at = session.get("created_at")
            if isinstance(created_at, datetime):
                if created_at.tzinfo is None:
                    created_at = created_at.replace(tzinfo=timezone.utc)
                if datetime.now(timezone.utc) - created_at >= timedelta(minutes=30):
                    self.auth_sessions.delete_one({"username": username, "session_id": session_id})
                    return False, "Phiên đăng nhập đã hết 30 phút."
        if username == "admin92005": return True, "ok"
        user = self.get_user(username)
        if not user: return False, "Session lost"
        if not user.get('is_active'):
            return False, "🔒 Tài khoản đã bị khóa hoặc hết hạn."
        return True, "ok"

    def end_login_session(self, username, session_id):
        if username and session_id:
            self.auth_sessions.delete_one({"username": username, "session_id": session_id})

    def log_violation(self, username, device_id, ip="unknown", custom_msg=None, existing_log=None):
        try:
            vietnam_now = datetime.utcnow() + timedelta(hours=7)
            timestamp = vietnam_now.strftime("%H:%M %d/%m/%Y")
            msg = custom_msg or f"Phát hiện đăng nhập lạ: {device_id[:8]}"
            log_entry = f"[{timestamp}] IP: {ip} | {msg}"
            
            current_log = existing_log
            if current_log is None:
                user = self.get_user(username)
                current_log = user.get('violation_log') or ""
            
            entries = ([log_entry] + current_log.split("\n"))[:10]
            new_log = "\n".join(entries)
            self.update_user(username, {"violation_log": new_log})
        except: pass

    def update_expiration(self, username, delta_days=30):
        user = self.get_user(username)
        if not user: return False
        
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        current_exp = user.get('expires_at')
        if current_exp:
            base_date = datetime.fromisoformat(current_exp.replace('Z', '+00:00'))
            if base_date.astimezone() < vietnam_now.astimezone():
                base_date = vietnam_now
        else:
            base_date = vietnam_now
            
        new_exp = (base_date + timedelta(days=delta_days)).isoformat()
        return self.update_user(username, {"expires_at": new_exp, "is_active": True})

    def update_user(self, username, data):
        try:
            result = self.users.update_one({"username": username}, {"$set": data})
            return result.modified_count > 0 or result.matched_count > 0
        except Exception: return False

    def get_all_users(self):
        try:
            users = list(self.users.find().sort("created_at", pymongo.DESCENDING))
            for u in users:
                u["_id"] = str(u["_id"])
            return users
        except: return []

    def delete_user(self, username, manual_confirm=False):
        if not manual_confirm:
            return False
            
        try:
            result = self.users.delete_one({"username": username})
            return result.deleted_count > 0
        except: return False

    def update_student_cache(self, username, metrics_data):
        vietnam_now = datetime.utcnow() + timedelta(hours=7)
        data = {
            "metrics_cache": metrics_data,
            "last_cache_update": vietnam_now.isoformat()
        }
        return self.update_user(username, data)

    def get_users_for_sync(self):
        try:
            users = list(self.users.find({"is_active": True, "cccd": {"$ne": None}}))
            for u in users:
                u["_id"] = str(u["_id"])
            return users
        except: return []

    @staticmethod
    def generate_device_id(user_agent, ip):
        data = f"{user_agent}|{ip}"
        return hashlib.sha256(data.encode()).hexdigest()

def get_current_device_info():
    try:
        if hasattr(st, "context"):
            headers = st.context.headers
            ua = headers.get("User-Agent", "unknown-ua")
            ip = headers.get("X-Forwarded-For", "").split(",")[0] or headers.get("Remote-Addr", "unknown-ip")
        else:
            ua, ip = "local-ua", "local-ip"
        return ua, ip
    except: return "hidden-ua", "hidden-ip"

# --- INITIALIZE GLOBAL MONGODB INSTANCE ---
db_mongo = MongoManager()
