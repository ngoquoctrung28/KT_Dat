# -*- coding: utf-8 -*-
"""
Main Entry Point - Refactored DAT Management System
Unifies routing, authentication, and modular UI components.
"""
import streamlit as st
import sys
import io

# Force UTF-8 for terminal/log output
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
except: pass

# Setup page config FIRST
st.set_page_config(
    page_title="Hệ thống DAT - Unified",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Core & UI Imports
from core.auth import show_auth_page
from core.center_router import clear_center_session_state, render_center_search_ui
from core.mongodb_manager import db_mongo

def init_app_session():
    """Initializes session state variables if not already set"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None

def main():
    """Main routing and bootstrap logic"""
    init_app_session()
    
    if not st.session_state.authenticated:
        if st.session_state.get("_dat_user_context") is not None:
            clear_center_session_state()
        show_auth_page()
    else:
        if st.session_state.get("_dat_user_context") != st.session_state.user:
            clear_center_session_state()
            st.session_state._dat_user_context = st.session_state.user

        # --- SECURITY MIDDLEWARE ---
        from core.mongodb_manager import get_current_device_info
        ua, ip = get_current_device_info()
        device_id = db_mongo.generate_device_id(ua, ip)
        
        is_valid, msg = db_mongo.check_session_integrity(st.session_state.user, device_id)
        if not is_valid:
            st.session_state.authenticated = False
            st.session_state.user = None
            st.error(msg)
            if st.button("Trở về Đăng nhập"):
                st.rerun()
            st.stop()
            
        # --- ROLE-BASED ROUTING ---
        if st.session_state.role == "admin":
            from HV.admin_ui import show_admin_dashboard
            show_admin_dashboard()
        else:
            st.markdown("""
                <style>
                #MainMenu {visibility: hidden;}
                header {visibility: hidden;}
                .stAppDeployButton {display:none;}
                footer {visibility: hidden;}
                </style>
            """, unsafe_allow_html=True)
            render_center_search_ui(st.session_state.user)
            
            with st.sidebar:
                st.markdown(f"**👤 User:** `{st.session_state.user}`")
                if st.button("🔒 Đăng xuất", use_container_width=True):
                    st.session_state.authenticated = False
                    st.rerun()

if __name__ == "__main__":
    main()
