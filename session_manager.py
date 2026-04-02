"""
Session management module for Streamlit app (port 8503)
Handles session timeout, remember me, and device tracking
"""

import streamlit as st
import datetime
import hashlib
from typing import Optional
from db_utils import (
    update_last_activity, check_session_timeout as db_check_timeout,
    set_remember_token, check_remember_token, clear_remember_token,
    register_device, check_device, send_notification
)

# Session timeout constants
IDLE_TIMEOUT_MINUTES = 15      # Logout after 15 minutes of no activity
ACTIVE_TIMEOUT_MINUTES = 45    # Extend to 45 minutes if user is active


def get_device_id() -> str:
    """Generate unique device ID from IP, UserAgent, and machine info"""
    # Get client IP and user agent from Streamlit
    try:
        # In production, you might get this from headers or other sources
        # For now, we'll use a session-based approach
        if 'client_ip' not in st.session_state:
            # Generate a pseudo-device ID based on session
            import uuid
            st.session_state.client_ip = str(uuid.uuid4())[:8]
        
        if 'user_agent' not in st.session_state:
            st.session_state.user_agent = "Streamlit"
        
        # Combine to create device hash
        device_string = f"{st.session_state.client_ip}_{st.session_state.user_agent}"
        return hashlib.sha256(device_string.encode()).hexdigest()[:16]
    except:
        return "unknown_device"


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
    Check device and handle conflicts
    Returns: (allowed, conflict_info)
    """
    allowed, conflict_info = check_device(user_id, device_id)
    
    if not allowed and conflict_info:
        # Send notification to admin about device conflict
        user_name = conflict_info.get('user_name', 'Unknown')
        message = f"Tài khoản {user_name} đăng nhập từ thiết bị khác"
        send_notification('device_conflict', message, user_id)
        
        return False, conflict_info
    
    return True, None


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
    """Force logout user"""
    if 'user_id' in st.session_state and st.session_state.user_id:
        clear_remember_me(st.session_state.user_id)
    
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
    if st.session_state.user_id:
        # Check session validity
        if not check_session_valid():
            # Session expired
            force_logout()
            st.warning("⏱️ Phiên đăng nhập đã hết hạn. Vui lòng đăng nhập lại.")
            st.stop()
        
        # Update last activity
        update_user_activity()
