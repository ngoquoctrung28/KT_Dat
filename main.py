"""
Main Entry Point - Unified Streamlit Application
Merges Admin (app.py) and User (app_dat.py) interfaces
Role-based access control with unified login
"""

import streamlit as st
import pandas as pd
import os
import sys
import hashlib
import datetime
import time
import json
from io import BytesIO
from pathlib import Path

# Setup page config FIRST (before any other Streamlit calls)
st.set_page_config(
    page_title="Quản lý Học viên & Tra cứu DAT",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import database utilities
try:
    from db_utils import (
        init_database, create_user, authenticate_user, approve_user, reject_user,
        get_pending_users, get_active_users, update_user, delete_user, disable_user,
        get_notifications, mark_notification_read, send_notification,
        check_device, register_device, set_remember_token, check_remember_token,
        clear_remember_token, update_last_activity, hash_password
    )
    DB_AVAILABLE = True
except ImportError as e:
    DB_AVAILABLE = False
    st.error(f"Database module not available: {e}")

# Import existing app modules
from styles import apply_custom_styles
from config_utils import init_session_state, setup_page_config
from data_manager import (
    save_student_table, save_dat_table, save_lt_table, save_cabin_table,
    save_dat_table_1, save_dat_table_2, save_lt_table_2, save_cabin_table_2,
    load_dat_table, load_lt_table, load_cabin_table,
    load_dat_table_1, load_dat_table_2, load_lt_table_2, load_cabin_table_2,
    load_from_data_xlsx, save_combined_excel, cleanup_duplicates_in_data_xlsx,
    delete_saved_file, save_file_to_disk, load_excel_file, combine_dataframes,
    check_and_auto_sync, save_dat_excel_file, load_dat_excel_info,
    get_saved_dat_excel_path, save_combined_df, save_exported_data,
    load_student_table, load_latest_combined_df,
    UPLOADED_FILES_DIR, BACKUP_DIR,
    STUDENT_TABLE_FILE, DAT_TABLE_FILE, LT_TABLE_FILE, CABIN_TABLE_FILE,
    DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE
)
from excel_processor import (
    check_trang_thai_dat, normalize_cccd, compare_cccd, normalize_date,
    map_khoa_from_dat_to_sheet1, match_dat_record, is_valid_excel_file,
    export_to_excel, export_to_csv, normalize_file_name, export_combined_report_excel
)
from ai_utils import (
    get_openai_client, normalize_name, normalize_name_with_ai,
    fuzzy_match_names_with_ai, optimize_sync_with_ai, is_dat_row_matched_with_sheet1,
    fetch_dat_for_student_bg, capitalize_words, check_duplicate_student,
    check_khoa_exists, find_student_info_by_file, map_column_names, get_value_from_row,
    deduplicate_dat_table, deduplicate_student_table
)
from ui_components import show_header, show_stats_card, show_footer, paginate_dataframe
from dat_utils import DatScraper

import concurrent.futures
import plotly.express as px
import plotly.graph_objects as go
import zipfile
import re
from functools import lru_cache

# ============================================
# FIXED ADMIN CREDENTIALS
# ============================================
ADMIN_USERNAME = "admin92005"
ADMIN_PASSWORD = "@92005@"

# ============================================
# SESSION MANAGEMENT
# ============================================
def init_main_session_state():
    """Initialize main app session state"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'device_id' not in st.session_state:
        st.session_state.device_id = None
    if 'last_activity' not in st.session_state:
        st.session_state.last_activity = datetime.datetime.now()
    if 'remember_me' not in st.session_state:
        st.session_state.remember_me = False
    if 'login_time' not in st.session_state:
        st.session_state.login_time = None
    
    # Initialize app-specific session states
    init_session_state()

def get_device_id():
    """Generate unique device ID"""
    import hashlib
    # Get client info from headers if available
    try:
        if 'client_ip' not in st.session_state:
            # Generate pseudo-device ID
            import uuid
            st.session_state.client_ip = str(uuid.uuid4())[:8]
        
        if 'user_agent' not in st.session_state:
            st.session_state.user_agent = "Streamlit"
        
        device_string = f"{st.session_state.client_ip}_{st.session_state.user_agent}"
        return hashlib.sha256(device_string.encode()).hexdigest()[:16]
    except:
        return "unknown_device"

def check_session_timeout():
    """Check if session has timed out"""
    if not st.session_state.authenticated:
        return True
    
    now = datetime.datetime.now()
    last_activity = st.session_state.last_activity
    elapsed_minutes = (now - last_activity).total_seconds() / 60
    
    # If user is active (has clicked/interacted), extend to 45-60 minutes
    # If idle (just viewing), timeout after 15 minutes
    if elapsed_minutes > 15:
        return False
    
    return True

def update_activity():
    """Update last activity timestamp"""
    st.session_state.last_activity = datetime.datetime.now()
    if st.session_state.user_id and DB_AVAILABLE:
        update_last_activity(st.session_state.user_id)

def logout():
    """Logout user"""
    if st.session_state.user_id and st.session_state.remember_me and DB_AVAILABLE:
        clear_remember_token(st.session_state.user_id)
    
    st.session_state.authenticated = False
    st.session_state.user = None
    st.session_state.role = None
    st.session_state.user_id = None
    st.session_state.device_id = None
    st.session_state.remember_me = False
    st.session_state.login_time = None

# ============================================
# AUTHENTICATION
# ============================================
def authenticate(username: str, password: str) -> tuple[bool, str, dict]:
    """
    Authenticate user - check admin first, then database
    Returns: (success, role, user_data)
    """
    # Check fixed admin credentials first
    if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
        return True, "admin", {
            "id": 0,
            "username": ADMIN_USERNAME,
            "full_name": "Administrator",
            "role": "admin",
            "status": "active"
        }
    
    # Check database for regular users
    if DB_AVAILABLE:
        success, user = authenticate_user(username, password)
        if success and user:
            # Check device
            device_id = get_device_id()
            allowed, conflict = check_device(user['id'], device_id)
            
            if not allowed:
                # Send notification to admin about device conflict
                send_notification(
                    'device_conflict',
                    f"Phát hiện đăng nhập từ thiết bị khác: {username}",
                    user['id']
                )
                return False, "device_conflict", user
            
            return True, user['role'], user
    
    return False, "", None

def show_login_page():
    """Display unified login page"""
    st.markdown("""
    <style>
    .login-container {
        max-width: 400px;
        margin: 2rem auto;
        padding: 2rem;
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
        border-radius: 16px;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5);
        border: 1px solid rgba(71, 85, 105, 0.5);
    }
    .login-icon {
        font-size: 3rem;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .login-title {
        font-size: 1.5rem;
        font-weight: 700;
        color: #e2e8f0;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .login-subtitle {
        font-size: 0.9rem;
        color: #94a3b8;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    </style>
    <div class="login-container">
        <div class="login-icon">🎓</div>
        <div class="login-title">Quản lý Học viên & Tra cứu DAT</div>
        <div class="login-subtitle">Đăng nhập để tiếp tục</div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Check for remember me cookie first
        if DB_AVAILABLE and not st.session_state.authenticated:
            # This would check cookies in a real deployment
            pass
        
        # Create tabs for Login and Register
        tab_login, tab_register = st.tabs(["🔓 Đăng nhập", "📝 Đăng ký"])
        
        with tab_login:
            with st.form("login_form"):
                username = st.text_input("👤 Tài khoản", placeholder="Nhập tài khoản")
                password = st.text_input("🔑 Mật khẩu", type="password", placeholder="Nhập mật khẩu")
                remember_me = st.checkbox("📝 Ghi nhớ đăng nhập", value=False)
                
                submitted = st.form_submit_button("🔓 ĐĂNG NHẬP", use_container_width=True, type="primary")
                
                if submitted:
                    if not username or not password:
                        st.error("❌ Vui lòng nhập đầy đủ thông tin!")
                    else:
                        success, role, user_data = authenticate(username, password)
                        
                        if success:
                            # Register device
                            device_id = get_device_id()
                            if DB_AVAILABLE and user_data['id'] != 0:  # Not fixed admin
                                register_device(user_data['id'], device_id)
                                if remember_me:
                                    set_remember_token(user_data['id'])
                            
                            # Set session state
                            st.session_state.authenticated = True
                            st.session_state.user = username
                            st.session_state.role = role
                            st.session_state.user_id = user_data['id']
                            st.session_state.device_id = device_id
                            st.session_state.remember_me = remember_me
                            st.session_state.last_activity = datetime.datetime.now()
                            st.session_state.login_time = datetime.datetime.now()
                            
                            st.success("✅ Đăng nhập thành công!")
                            time.sleep(0.5)
                            st.rerun()
                        elif role == "device_conflict":
                            st.error("❌ Tài khoản đang đăng nhập trên thiết bị khác!")
                            st.info("🔔 Thông báo đã được gửi đến Admin.")
                        else:
                            st.error("❌ Tài khoản hoặc mật khẩu không đúng!")
                            st.info("💡 Tài khoản đang chờ phê duyệt sẽ không thể đăng nhập.")
        
        with tab_register:
            st.markdown("""
            <div style="text-align: center; margin-bottom: 1rem;">
                <div style="font-size: 2rem; margin-bottom: 0.5rem;">📝</div>
                <div style="font-size: 1.1rem; font-weight: 600; color: #e2e8f0;">Đăng ký tài khoản mới</div>
                <div style="font-size: 0.85rem; color: #94a3b8;">Tài khoản sẽ chờ Admin phê duyệt</div>
            </div>
            """, unsafe_allow_html=True)
            
            if DB_AVAILABLE:
                with st.form("register_form"):
                    reg_username = st.text_input("👤 Tên đăng nhập *", placeholder="Nhập username")
                    reg_password = st.text_input("🔑 Mật khẩu *", type="password", placeholder="Ít nhất 6 ký tự")
                    reg_password_confirm = st.text_input("🔑 Xác nhận mật khẩu *", type="password")
                    reg_fullname = st.text_input("👤 Họ và tên *", placeholder="Nhập họ tên đầy đủ")
                    reg_phone = st.text_input("📱 Số điện thoại", placeholder="Nhập số điện thoại")
                    reg_email = st.text_input("📧 Email", placeholder="Nhập email")
                    
                    submitted_reg = st.form_submit_button("📝 ĐĂNG KÝ", use_container_width=True, type="primary")
                    
                    if submitted_reg:
                        # Validate
                        if not all([reg_username, reg_password, reg_fullname]):
                            st.error("❌ Vui lòng điền đầy đủ thông tin bắt buộc!")
                        elif reg_password != reg_password_confirm:
                            st.error("❌ Mật khẩu không khớp!")
                        elif len(reg_password) < 6:
                            st.error("❌ Mật khẩu phải có ít nhất 6 ký tự!")
                        else:
                            success, message = create_user(
                                username=reg_username,
                                password=reg_password,
                                full_name=reg_fullname,
                                phone=reg_phone,
                                email=reg_email,
                                role='user',
                                status='pending'
                            )
                            
                            if success:
                                st.success("✅ Đăng ký thành công!")
                                st.info("⏳ Tài khoản đang chờ Admin phê duyệt.")
                                st.info("🔔 Bạn sẽ nhận được thông báo khi tài khoản được kích hoạt.")
                            else:
                                st.error(f"❌ {message}")
            else:
                st.warning("⚠️ Hệ thống đăng ký tạm thời không khả dụng.")

# ============================================
# ADMIN INTERFACE (from app.py)
# ============================================
def show_admin_interface():
    """Display admin interface - all features from app.py"""
    # Initialize session state
    init_session_state()
    
    # Sidebar for admin
    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #dc2626 0%, #ef4444 100%); 
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 1rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(239, 68, 68, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🔴 Admin: {st.session_state.user}</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # Logout button
        if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
            logout()
            st.rerun()
        
        st.markdown("---")
        
        # File management section
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); 
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(59, 130, 246, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">📁 Quản lý File</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # File uploader
        uploaded_files = st.file_uploader(
            "➕ Thêm file dữ liệu (.xls, .xlsx)",
            type=["xls", "xlsx"],
            accept_multiple_files=True,
            key="uploader_main"
        )
        
        if uploaded_files:
            for uploaded_file in uploaded_files:
                if uploaded_file.name not in st.session_state.dataframes:
                    with st.spinner(f"Đang đọc file {uploaded_file.name}..."):
                        try:
                            file_bytes = uploaded_file.read()
                            save_path = save_file_to_disk(file_bytes, uploaded_file.name)
                            if save_path:
                                sheets = load_excel_file(save_path)
                                if sheets:
                                    st.session_state.dataframes[uploaded_file.name] = sheets
                                    st.session_state.combined_df = combine_dataframes(
                                        st.session_state.dataframes,
                                        existing_df=st.session_state.combined_df
                                    )
                                    if st.session_state.combined_df is not None:
                                        save_combined_df(st.session_state.combined_df)
                                    check_and_auto_sync()
                                    st.success(f"✅ Đã tải: {uploaded_file.name}")
                                    st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi khi tải file {uploaded_file.name}: {e}")
        
        # Show uploaded files
        if st.session_state.dataframes:
            with st.expander("📋 Danh sách file đã tải", expanded=True):
                for fn in list(st.session_state.dataframes.keys()):
                    col_f1, col_f2 = st.columns([4, 1])
                    with col_f1:
                        st.caption(f"📎 {fn}")
                    with col_f2:
                        if st.button("🗑️", key=f"del_{fn}"):
                            if delete_saved_file(fn):
                                del st.session_state.dataframes[fn]
                                if st.session_state.dataframes:
                                    st.session_state.combined_df = combine_dataframes(
                                        st.session_state.dataframes, existing_df=None
                                    )
                                    if st.session_state.combined_df is not None:
                                        save_combined_df(st.session_state.combined_df)
                                else:
                                    st.session_state.combined_df = None
                                check_and_auto_sync()
                                st.rerun()
        
        st.markdown("---")
        
        # Configuration
        with st.expander("⚙️ Cấu hình & Đồng bộ", expanded=False):
            st.markdown("### 🔑 OpenAI API Key")
            api_key_input = st.text_input(
                "Nhập OpenAI API Key",
                value=st.session_state.get("openai_api_key", ""),
                type="password",
                key="openai_api_key_input"
            )
            if api_key_input:
                st.session_state["openai_api_key"] = api_key_input
            
            st.markdown("---")
            st.markdown("### 🔄 Đồng bộ Dữ liệu")
            sync_enabled = st.checkbox(
                "Bật đồng bộ tự động",
                value=st.session_state.sync_config['sync_enabled']
            )
            st.session_state.sync_config['sync_enabled'] = sync_enabled
            
            if sync_enabled:
                st.info("🔄 Đồng bộ tự động: Mỗi 10 phút")
        
        # Notifications for admin
        if DB_AVAILABLE:
            st.markdown("---")
            notifications = get_notifications(unread_only=True)
            if notifications:
                with st.expander(f"🔔 Thông báo ({len(notifications)})", expanded=True):
                    for notif in notifications:
                        col1, col2 = st.columns([4, 1])
                        with col1:
                            st.info(f"**{notif['type']}**: {notif['message']}")
                        with col2:
                            if st.button("✓", key=f"read_{notif['id']}"):
                                mark_notification_read(notif['id'])
                                st.rerun()
    
    # Main content tabs
    tab0, tab1, tab2, tab3 = st.tabs(["👥 Bảng Thông tin", "📊 Tổng hợp", "📈 Báo cáo", "👤 Quản lý tài khoản"])
    
    # Tab 0: Student Info
    with tab0:
        show_admin_student_tab()
    
    # Tab 1: Combined Data
    with tab1:
        show_admin_combined_tab()
    
    # Tab 2: Reports
    with tab2:
        show_admin_report_tab()
    
    # Tab 3: Account Management
    with tab3:
        show_admin_account_management()

def show_admin_student_tab():
    """Admin Student Information Tab"""
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%); 
                padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(59, 130, 246, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">👥 Thông tin Học viên</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Load data if empty
    if len(st.session_state.student_table) == 0:
        saved_table = load_student_table()
        if saved_table and len(saved_table) > 0:
            st.session_state.student_table = saved_table
        else:
            st.session_state.student_table = [{
                'STT': 1, 'Họ và tên': '', 'Khoá': '', 'Ngày sinh': '',
                'CCCD': '', 'Địa chỉ': '', 'Thầy': ''
            }]
    
    # Show data editor
    st.info("💡 Nhấn đúp vào ô để chỉnh sửa. Thêm dòng mới ở dưới cùng.")
    
    edited_df = st.data_editor(
        pd.DataFrame(st.session_state.student_table),
        num_rows="dynamic",
        use_container_width=True,
        height=500,
        key="student_editor"
    )
    
    # Save changes
    if st.button("💾 Lưu thay đổi", type="primary"):
        st.session_state.student_table = edited_df.to_dict('records')
        save_student_table()
        st.success("✅ Đã lưu!")

def show_admin_combined_tab():
    """Admin Combined Data Tab"""
    st.markdown("""
    <div style="background: linear-gradient(135deg, #059669 0%, #10b981 50%, #34d399 100%); 
                padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(16, 185, 129, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">📊 Tổng hợp Dữ liệu</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.combined_df is not None:
        st.success(f"✅ Tổng hợp từ {len(st.session_state.dataframes)} file")
        st.dataframe(st.session_state.combined_df, use_container_width=True, height=500)
        
        # Export buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("📥 Xuất Excel", use_container_width=True):
                output = BytesIO()
                st.session_state.combined_df.to_excel(output, index=False, engine='openpyxl')
                output.seek(0)
                st.download_button(
                    label="📥 Tải xuống Excel",
                    data=output,
                    file_name=f"Tong_hop_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
    else:
        st.info("ℹ️ Chưa có dữ liệu. Vui lòng tải lên file Excel ở sidebar.")

def show_admin_report_tab():
    """Admin Reports Tab"""
    st.markdown("""
    <div style="background: linear-gradient(135deg, #7c3aed 0%, #8b5cf6 50%, #a78bfa 100%); 
                padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(139, 92, 246, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">📈 Báo cáo</h2>
    </div>
    """, unsafe_allow_html=True)
    
    st.info("📊 Báo cáo thống kê sẽ được hiển thị ở đây")
    
    if st.session_state.combined_df is not None:
        # Basic statistics
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Tổng số học viên", len(st.session_state.combined_df))
        with col2:
            st.metric("Số file đã tải", len(st.session_state.dataframes))
        with col3:
            st.metric("Cột dữ liệu", len(st.session_state.combined_df.columns))

def show_admin_account_management():
    """Admin Account Management Tab"""
    st.markdown("""
    <div style="background: linear-gradient(135deg, #dc2626 0%, #ef4444 50%, #f87171 100%); 
                padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(239, 68, 68, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">👤 Quản lý tài khoản</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if not DB_AVAILABLE:
        st.error("❌ Database không khả dụng!")
        return
    
    # Sub-tabs for account management
    tab_active, tab_pending, tab_create = st.tabs(["✅ Tài khoản đang hoạt động", "⏳ Tài khoản chờ phê duyệt", "➕ Tạo tài khoản"])
    
    with tab_active:
        show_active_accounts()
    
    with tab_pending:
        show_pending_accounts()
    
    with tab_create:
        show_create_account()

def show_active_accounts():
    """Show active user accounts"""
    st.markdown("#### ✅ Tài khoản đang hoạt động")
    
    users = get_active_users()
    if users:
        for user in users:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 2, 1.5, 2, 2])
                
                with col1:
                    st.write(f"**{user['username']}**")
                with col2:
                    st.write(user['full_name'])
                with col3:
                    st.write(f"🔰 {user['role']}")
                with col4:
                    device_short = user['device_id'][:8] + "..." if user['device_id'] else "Chưa có"
                    st.write(f"📱 {device_short}")
                with col5:
                    btn_col1, btn_col2, btn_col3 = st.columns(3)
                    with btn_col1:
                        if st.button("✏️", key=f"edit_{user['id']}"):
                            st.session_state.editing_user = user['id']
                    with btn_col2:
                        if st.button("🗑️", key=f"delete_{user['id']}"):
                            if delete_user(user['id']):
                                st.success("Đã xóa!")
                                st.rerun()
                    with btn_col3:
                        if st.button("🔒", key=f"disable_{user['id']}"):
                            if disable_user(user['id']):
                                st.success("Đã khóa!")
                                st.rerun()
                
                st.markdown("---")
    else:
        st.info("Chưa có tài khoản nào đang hoạt động.")

def show_pending_accounts():
    """Show pending user accounts"""
    st.markdown("#### ⏳ Tài khoản chờ phê duyệt")
    
    users = get_pending_users()
    if users:
        for user in users:
            with st.container():
                col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1.5, 1.5])
                
                with col1:
                    st.write(f"**{user['username']}**")
                with col2:
                    st.write(user['full_name'])
                with col3:
                    st.write(user['email'] or "Không có email")
                with col4:
                    created = user['created_at'][:10] if user['created_at'] else 'N/A'
                    st.write(f"📅 {created}")
                with col5:
                    btn_col1, btn_col2 = st.columns(2)
                    with btn_col1:
                        if st.button("✅", key=f"approve_{user['id']}"):
                            if approve_user(user['id']):
                                st.success("Đã chấp nhận!")
                                st.rerun()
                    with btn_col2:
                        if st.button("❌", key=f"reject_{user['id']}"):
                            if reject_user(user['id']):
                                st.success("Đã từ chối!")
                                st.rerun()
                
                st.markdown("---")
    else:
        st.info("Không có tài khoản nào đang chờ phê duyệt.")

def show_create_account():
    """Show create account form"""
    st.markdown("#### ➕ Tạo tài khoản trực tiếp")
    
    with st.form("create_account_form"):
        new_username = st.text_input("👤 Tên đăng nhập *", placeholder="Nhập username")
        new_password = st.text_input("🔑 Mật khẩu *", type="password", placeholder="Ít nhất 6 ký tự")
        new_fullname = st.text_input("👤 Họ và tên *", placeholder="Nhập họ tên đầy đủ")
        new_phone = st.text_input("📱 Số điện thoại", placeholder="Nhập số điện thoại")
        new_role = st.selectbox("🔰 Quyền", ["user", "admin"], index=0)
        
        submitted = st.form_submit_button("➕ Tạo tài khoản", type="primary")
        
        if submitted:
            if not all([new_username, new_password, new_fullname]):
                st.error("❌ Vui lòng điền đầy đủ thông tin bắt buộc!")
            elif len(new_password) < 6:
                st.error("❌ Mật khẩu phải có ít nhất 6 ký tự!")
            else:
                success, message = create_user(
                    username=new_username,
                    password=new_password,
                    full_name=new_fullname,
                    phone=new_phone,
                    role=new_role,
                    status='active'
                )
                
                if success:
                    st.success(f"✅ {message}")
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error(f"❌ {message}")

# ============================================
# USER INTERFACE (from app_dat.py)
# ============================================
def show_user_interface():
    """Display user interface - DAT lookup only"""
    # Initialize DAT session state
    init_dat_session_state()
    
    # Sidebar for user
    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #059669 0%, #10b981 100%); 
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 1rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(16, 185, 129, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🟢 User: {st.session_state.user}</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # DAT Connection
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); 
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(59, 130, 246, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🌐 Kết nối DAT</h3>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("🔗 Đăng nhập DAT Website", type="primary", use_container_width=True):
            with st.spinner("Đang kết nối..."):
                if st.session_state.dat_scraper is None:
                    st.session_state.dat_scraper = DatScraper()
                success, msg = st.session_state.dat_scraper.login()
                if success:
                    st.session_state.dat_logged_in = True
                    st.success("✅ Đã kết nối DAT!")
                else:
                    st.error(f"❌ {msg}")
        
        if st.session_state.dat_logged_in:
            st.info("💡 Đã kết nối DAT")
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("🚀 Kiểm Nhanh", use_container_width=True):
                    # Run quick check
                    st.info("🔄 Đang kiểm tra...")
            with col2:
                if st.button("🔄 Kiểm Tất cả", use_container_width=True):
                    # Run full check
                    st.info("🔄 Đang kiểm tra tất cả...")
        
        st.markdown("---")
        
        # Logout button
        if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
            logout()
            st.rerun()
    
    # Main content - DAT Lookup only
    user_display = st.session_state.user
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); 
                padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(71, 85, 105, 0.5);">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <h1 style="color: #e2e8f0; margin: 0; font-size: 1.8rem; font-weight: 700;">
                    🔍 Tra cứu DAT
                </h1>
                <p style="color: #94a3b8; margin: 0.3rem 0 0 0; font-size: 0.9rem;">
                    Tra cứu thông tin học viên lái xe
                </p>
            </div>
            <div style="text-align: right;">
                <p style="color: #64748b; margin: 0; font-size: 0.8rem;">
                    👤 {user_display}
                </p>
                <p style="color: #10b981; margin: 0.2rem 0 0 0; font-size: 0.75rem;">
                    ✅ Đã đăng nhập
                </p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # DAT Search Section
    st.markdown("### 🔍 Tra cứu lẻ")
    
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        search_query = st.text_input("Nhập CCCD hoặc Tên:", placeholder="VD: 092206004072")
    with col2:
        course_options = ["Tất cả các khóa"] + list(st.session_state.dat_courses.values())
        selected_course = st.selectbox("Chọn khóa học:", course_options)
    with col3:
        st.write("")
        st.write("")
        if st.button("🔎 Tra cứu", type="primary", use_container_width=True):
            if not search_query.strip():
                st.warning("Vui lòng nhập CCCD hoặc Tên!")
            elif not st.session_state.dat_logged_in:
                st.error("Vui lòng đăng nhập DAT Website trước!")
            else:
                with st.spinner("Đang tra cứu..."):
                    # Perform search
                    course_key = "ALL"
                    if selected_course != "Tất cả các khóa":
                        for k, v in st.session_state.dat_courses.items():
                            if v == selected_course:
                                course_key = k
                                break
                    
                    results, msg = st.session_state.dat_scraper.search_student(
                        course_key, search_query.strip()
                    )
                    if results:
                        st.session_state.dat_search_results = results
                        st.success(f"✅ Tìm thấy {len(results)} kết quả!")
                    else:
                        st.warning(f"⚠️ {msg}")
    
    # Show search results
    if st.session_state.dat_search_results:
        with st.expander(f"📥 Kết quả ({len(st.session_state.dat_search_results)})", expanded=True):
            df_results = pd.DataFrame(st.session_state.dat_search_results)
            st.dataframe(df_results, use_container_width=True)
    
    # Session status
    st.markdown("---")
    st.caption(f"⏱️ Phiên đăng nhập: {(datetime.datetime.now() - st.session_state.login_time).seconds // 60} phút")

def init_dat_session_state():
    """Initialize DAT-specific session state"""
    if 'dat_logged_in' not in st.session_state:
        st.session_state.dat_logged_in = False
    if 'dat_current_user' not in st.session_state:
        st.session_state.dat_current_user = None
    if 'dat_table' not in st.session_state:
        st.session_state.dat_table = []
    if 'dat_courses' not in st.session_state:
        st.session_state.dat_courses = {"ALL": "Tất cả các khóa"}
    if 'dat_scraper' not in st.session_state:
        st.session_state.dat_scraper = None
    if 'dat_search_results' not in st.session_state:
        st.session_state.dat_search_results = []
    if 'dat_selected_rows' not in st.session_state:
        st.session_state.dat_selected_rows = []

# ============================================
# MAIN APPLICATION
# ============================================
def main():
    """Main application entry point"""
    # Initialize database
    if DB_AVAILABLE:
        init_database()
    
    # Initialize session state
    init_main_session_state()
    
    # Apply custom styles
    apply_custom_styles()
    
    # Show header
    show_header()
    
    # Check authentication
    if not st.session_state.authenticated:
        show_login_page()
    else:
        # Check session timeout
        if not check_session_timeout():
            st.warning("⏱️ Phiên đăng nhập đã hết hạn (15 phút không hoạt động)")
            logout()
            st.rerun()
        
        # Update activity
        update_activity()
        
        # Show appropriate interface based on role
        if st.session_state.role == "admin":
            show_admin_interface()
        else:
            show_user_interface()
    
    # Show footer
    show_footer()

if __name__ == "__main__":
    main()
