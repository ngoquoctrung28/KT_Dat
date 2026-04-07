"""
Session management module for Streamlit app (port 8503)
Handles session timeout, remember me, and device tracking
"""

import streamlit as st
import datetime
import hashlib
import uuid
from typing import Optional
from db_utils import (
    update_last_activity, check_session_timeout as db_check_timeout,
    set_remember_token, check_remember_token, clear_remember_token,
    register_device, check_device, send_notification
)

# Session timeout constants
# Adjusted to 30 minutes as requested
IDLE_TIMEOUT_MINUTES = 30      # 30 minutes
ACTIVE_TIMEOUT_MINUTES = 30


def get_device_id() -> str:
    """Generate unique session ID for this specific tab/instance"""
    if 'device_id_internal' not in st.session_state:
        # Use a random UUID for each new Streamlit session state (tab/page load)
        # This treats each tab as a unique "device/session" instance
        st.session_state.device_id_internal = str(uuid.uuid4())[:16]
    
    return st.session_state.device_id_internal


def update_user_activity():
    """Update last activity timestamp for current user"""
    if 'user_id' in st.session_state and st.session_state.user_id:
        update_last_activity(st.session_state.user_id)
        st.session_state.last_activity = datetime.datetime.now()


def check_session_valid() -> bool:
    """Check if current session is still valid (not timed out)"""
    if 'user_id' not in st.session_state or not st.session_state.user_id:
        return False
    
    if 'last_activity' not in st.session_state:
        return False
    
    now = datetime.datetime.now()
    last_activity = st.session_state.last_activity
    
    if last_activity is None:
        last_activity = now
        st.session_state.last_activity = now
        
    # Calculate elapsed time
    elapsed_minutes = (now - last_activity).total_seconds() / 60
    
    # If user has been active (clicked, typed, etc.), extend session
    if 'user_active' in st.session_state and st.session_state.user_active:
        if elapsed_minutes > ACTIVE_TIMEOUT_MINUTES:
            # Extended session also expired
            return False
        # Reset active flag
        st.session_state.user_active = False
        return True
    
    # Check idle timeout
    if elapsed_minutes > IDLE_TIMEOUT_MINUTES:
        return False
    
    return True


def extend_session():
    """Extend session timeout when user is active"""
    if 'user_id' in st.session_state:
        st.session_state.user_active = True
        st.session_state.last_activity = datetime.datetime.now()
        update_user_activity()


def set_remember_me_cookie(user_id: int) -> str:
    """Set remember me cookie/token for user"""
    token, expiry = set_remember_token(user_id)
    
    # Store in session state for cookie handling
    st.session_state.remember_token = token
    st.session_state.remember_expiry = expiry
    
    return token


def check_remember_me() -> Optional[dict]:
    """Check if remember me token exists and is valid"""
    # Check session state for token
    if 'remember_token' in st.session_state and st.session_state.remember_token:
        user = check_remember_token(st.session_state.remember_token)
        if user:
            return user
    
    return None


def clear_remember_me(user_id: int):
    """Clear remember me token"""
    clear_remember_token(user_id)
    if 'remember_token' in st.session_state:
        del st.session_state.remember_token
    if 'remember_expiry' in st.session_state:
        del st.session_state.remember_expiry


def handle_device_check(user_id: int, device_id: str) -> tuple[bool, Optional[dict]]:
    """
    Check if the current session ID matches the one stored in the DB for this user.
    If not, it means another session (tab/device) has logged in since.
    """
    from db_utils import check_device
    return check_device(user_id, device_id)


def register_user_device(user_id: int, ip: str = "", user_agent: str = ""):
    """Register current device for user"""
    device_id = get_device_id()
    return register_device(user_id, device_id, ip, user_agent)


def init_session_state():
    """Initialize session state variables"""
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'last_activity' not in st.session_state:
        st.session_state.last_activity = datetime.datetime.now()
    if 'user_active' not in st.session_state:
        st.session_state.user_active = False
    if 'remember_me' not in st.session_state:
        st.session_state.remember_me = False


def force_logout():
    """Force logout user and completely wipe session state"""
    if 'user_id' in st.session_state and st.session_state.user_id:
        clear_remember_me(st.session_state.user_id)
    
    # 1. Clear application data cache
    try:
        st.cache_data.clear()
        st.cache_resource.clear()
    except Exception:
        pass

    # 2. Delete all keys in session_state to guarantee a clean slate
    for key in list(st.session_state.keys()):
        del st.session_state[key]
        
    # 3. Re-initialize minimal state
    st.session_state.user_id = None
    st.session_state.username = None
    st.session_state.last_activity = None
    st.session_state.user_active = False


def session_monitor():
    """
    Monitor session and auto-logout if expired
    Call this at the beginning of each page
    """
    init_session_state()
    
    # Check if user is logged in
    if 'user_id' in st.session_state and st.session_state.user_id:
        # 1. Check session validity (timeout)
        if not check_session_valid():
            # Session expired
            force_logout()
            st.warning("⏱️ Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.")
            st.stop()
        
        # 2. Check for multi-session conflict (One Account, One Session)
        current_user_id = st.session_state.user_id
        current_device_id = get_device_id()
        is_allowed, conflict_info = handle_device_check(current_user_id, current_device_id)
        
        if not is_allowed:
            # Security Alert: Account taken over by another session
            force_logout()
            st.error("⚠️ Cảnh báo Bảo mật: Tài khoản của bạn đang được sử dụng ở một trình duyệt hoặc thiết bị khác.")
            st.info("Để bảo vệ tài khoản, phiên làm việc này đã bị dừng. Vui lòng đăng nhập lại nếu bạn muốn tiếp tục tra cứu tại đây.")
            st.stop()
        
        # 3. Update last activity
        update_user_activity()
