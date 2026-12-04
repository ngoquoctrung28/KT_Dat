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
from core.session_state import (
    clear_login_session,
    clear_session_cookie,
    get_session_cookie,
    login_session_expired,
    set_session_cookie,
    start_login_session,
)

def init_app_session():
    """Initializes session state variables if not already set"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'session_id' not in st.session_state:
        st.session_state.session_id = None
    if '_auth_cookie_synced' not in st.session_state:
        st.session_state._auth_cookie_synced = False


def _restore_session_from_cookie():
    """Rebuild authentication state after a browser refresh."""
    if st.session_state.get("_auth_cookie_checked"):
        return

    ready, cookie_session_id = get_session_cookie()
    if not ready:
        st.caption("Đang kiểm tra phiên đăng nhập...")
        st.stop()

    st.session_state._auth_cookie_checked = True
    if not cookie_session_id:
        return

    restored = db_mongo.restore_login_session(cookie_session_id)
    if not restored:
        clear_session_cookie()
        return

    st.session_state.authenticated = True
    st.session_state.user = restored["user"]
    st.session_state.role = restored["role"]
    st.session_state.session_id = restored["session_id"]
    start_login_session(st.session_state, restored["started_at"])


def _check_active_login_session():
    if not st.session_state.get("authenticated"):
        return
    valid, _ = db_mongo.check_session_integrity(
        st.session_state.get("user"),
        "",
        st.session_state.get("session_id"),
    )
    if not valid:
        st.session_state.authenticated = False
        st.session_state.user = None
        st.session_state.role = None
        st.session_state.session_id = None
        clear_login_session(st.session_state)
        clear_session_cookie()
        st.rerun()


if hasattr(st, "fragment"):
    _check_active_login_session = st.fragment(run_every="10s")(_check_active_login_session)
def main():
    """Main routing and bootstrap logic"""
    init_app_session()
    _check_active_login_session()

    if not st.session_state.authenticated:
        _restore_session_from_cookie()
    
    if not st.session_state.authenticated:
        if st.session_state.get("_dat_user_context") is not None:
            clear_center_session_state()
        show_auth_page()
    else:
        if not st.session_state.get("_auth_cookie_synced"):
            st.session_state._auth_cookie_synced = True
            set_session_cookie(st.session_state.get("session_id"))

        if "login_started_at" not in st.session_state:
            start_login_session(st.session_state)
        if login_session_expired(st.session_state):
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.role = None
            clear_login_session(st.session_state)
            clear_session_cookie()
            st.session_state._auth_cookie_synced = False
            st.warning("Phiên đăng nhập đã hết 30 phút. Vui lòng đăng nhập lại.")
            st.stop()

        if st.session_state.get("_dat_user_context") != st.session_state.user:
            clear_center_session_state()
            st.session_state._dat_user_context = st.session_state.user

        # --- SECURITY MIDDLEWARE ---
        is_valid, msg = db_mongo.check_session_integrity(
            st.session_state.user,
            "",
            st.session_state.get("session_id"),
        )
        if not is_valid:
            st.session_state.authenticated = False
            st.session_state.user = None
            st.session_state.role = None
            st.session_state.session_id = None
            clear_login_session(st.session_state)
            clear_session_cookie()
            st.rerun()
            
        # --- ROLE-BASED ROUTING ---
        if st.session_state.role == "admin":
            from HV.admin_ui import show_admin_dashboard
            show_admin_dashboard()
        else:
            st.markdown("""
                <style>
                .stAppViewContainer .main .block-container {
                    max-width: 100% !important;
                    width: 100% !important;
                    padding-left: 2rem !important;
                    padding-right: 2rem !important;
                }
                [data-testid="stMainBlockContainer"] {
                    max-width: 100% !important;
                    width: 100% !important;
                    padding-left: 2rem !important;
                    padding-right: 2rem !important;
                }
                [data-testid="stIFrame"],
                [data-testid="stIFrame"] iframe {
                    width: 100% !important;
                    max-width: 100% !important;
                }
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
                    db_mongo.end_login_session(
                        st.session_state.user,
                        st.session_state.get("session_id"),
                    )
                    st.session_state.authenticated = False
                    st.session_state.user = None
                    st.session_state.role = None
                    st.session_state.session_id = None
                    clear_login_session(st.session_state)
                    clear_session_cookie()
                    st.session_state._auth_cookie_synced = False
                    st.rerun()

if __name__ == "__main__":
    main()
