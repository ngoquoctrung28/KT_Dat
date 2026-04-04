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
            # Sử dụng phiên bản đầy đủ cho user
            show_user_interface_full()
    
    # Show footer
    show_footer()


# ============================================
# BỔ SUNG: FUNCTIONS TỪ app_dat.py VÀ app.py
# ============================================
# Phần này được thêm vào để đảm bảo đầy đủ tính năng
# KHÔNG thay đổi code phía trên - chỉ append thêm

# Import normalize_cccd nếu chưa có
try:
    from excel_processor import normalize_cccd
except ImportError:
    def normalize_cccd(cccd):
        """Normalize CCCD number"""
        if not cccd:
            return ''
        cccd_str = str(cccd).strip()
        cccd_clean = ''.join(c for c in cccd_str if c.isdigit())
        return cccd_clean

def display_detailed_sessions_ui(df_session):
    """
    Hiển thị chi tiết phiên học - từ app_dat.py
    Giữ nguyên UI và styling
    """
    if df_session.empty:
        st.info("Không có dữ liệu phiên học nào.")
        return

    st.markdown(f"**Tổng số phiên học:** {len(df_session)}")

    st.markdown("""
    <style>
    .session-card {
        background-color: var(--secondary-background-color);
        color: var(--text-color);
        border-top: 4px solid var(--primary-color);
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 16px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .session-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
    }
    .session-card.invalid {
        border-top-color: #ef4444;
    }
    .session-card.warning {
        border-top-color: #f59e0b;
    }
    .session-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 12px;
        padding-bottom: 8px;
        border-bottom: 1px solid rgba(128, 128, 128, 0.2);
        font-size: 1.1em;
        font-weight: 700;
    }
    .session-body {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 12px;
        margin-bottom: 8px;
        font-size: 0.95em;
    }
    .badge-valid {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid rgba(16, 185, 129, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-invalid {
        background-color: rgba(239, 68, 68, 0.15);
        color: #ef4444;
        border: 1px solid rgba(239, 68, 68, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-warning {
        background-color: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid rgba(245, 158, 11, 0.3);
        padding: 4px 12px;
        border-radius: 20px;
        font-size: 0.85em;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .note-box {
        margin-top: 12px;
        padding: 10px 14px;
        border-radius: 6px;
        background-color: rgba(128, 128, 128, 0.05);
        border-left: 4px solid #6b7280;
        font-size: 0.9em;
    }
    .note-error {
        background-color: rgba(239, 68, 68, 0.05);
        border-left-color: #ef4444;
        color: #ef4444;
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<div class="sessions-container" style="max-height: 550px; overflow-y: auto; padding-right: 12px; padding-top: 5px;">', unsafe_allow_html=True)

    for idx, row in df_session.iterrows():
        tt = str(row.get('TT', '')).strip()
        if tt == '1':
            status_text = 'Hợp lệ'
            card_class = "session-card"
            badge_class = "badge-valid"
        elif tt == '0':
            status_text = 'Không hợp lệ'
            card_class = "session-card invalid"
            badge_class = "badge-invalid"
        else:
            status_text = f"Lỗi ({tt})"
            card_class = "session-card invalid"
            badge_class = "badge-invalid"

        nd = str(row.get('N/D', '')).strip()
        nd_html = ""
        if nd and nd != 'None' and nd != 'nan':
            nd_html = f"<div class='note-box'>📸 <b>Tỷ lệ nhận diện:</b> {nd}</div>"

        dn_full = str(row.get('Thời Gian ĐN', '')).strip()
        dn_time = dn_full[:19] if len(dn_full) >= 19 else dn_full
        note_text = dn_full[19:].strip() if len(dn_full) > 19 else ""
        if note_text.startswith("-"):
            note_text = note_text[1:].strip()

        note_html = ""
        if note_text:
            note_html = f"<div class='note-box note-error'>⚠️ <b>Vi phạm:</b> {note_text}</div>"

        card_html = f'''<div class="{card_class}">
<div class="session-header"><span>🚘 Phiên {idx + 1}</span><span class="{badge_class}">{status_text}</span></div>
<div class="session-body"><span title="Thời gian đăng nhập">🕒 ĐN: <b>{dn_time}</b></span><span title="Thời gian đăng xuất">🚪 ĐX: <b>{row.get('Thời Gian ĐX', '')}</b></span></div>
<div class="session-body"><span title="Tổng thời gian">⏱️ TTG: <b>{row.get('Tổng TG', '')}</b></span><span title="Tổng quãng đường">📏 TQĐ: <b>{row.get('Tổng QĐ', '')}</b></span></div>{nd_html}{note_html}</div>'''

        st.markdown(card_html, unsafe_allow_html=True)

    st.markdown('</div>', unsafe_allow_html=True)


def deduplicate_dat_table(dat_table):
    """
    Loại bỏ trùng lặp trong bảng DAT - từ app_dat.py
    """
    seen = set()
    unique = []
    for row in dat_table:
        if isinstance(row, dict):
            name = str(row.get('Họ và tên', '')).strip()
            khoa = str(row.get('Khóa', '')).strip()
            cccd = normalize_cccd(str(row.get('CCCD', '')).strip())

            if name and khoa:
                key = f"{normalize_name(name)}_{khoa}"
            elif cccd:
                key = f"cccd_{cccd}"
            else:
                key = f"row_{len(unique)}"

            if key not in seen:
                seen.add(key)
                unique.append(row)
    return unique


def run_full_dat_lookup_user(only_missing=False):
    """
    Tra cứu DAT cho toàn bộ học viên - phiên bản đơn luồng cho User
    Từ app_dat.py - giữ nguyên logic
    """
    if not st.session_state.dat_table:
        return 0, 0

    total_students = len(st.session_state.dat_table)
    progress_bar = st.progress(0)
    status_text = st.empty()
    log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)

    updated_count = 0
    skipped_count = 0

    scraper = st.session_state.dat_scraper
    if not scraper:
        scraper = DatScraper()
        st.session_state.dat_scraper = scraper

    if not st.session_state.dat_logged_in:
        with log_container:
            st.error("❌ Chưa đăng nhập vào hệ thống DAT")
        return 0, 0

    for idx, student in enumerate(st.session_state.dat_table):
        progress = int(((idx + 1) / total_students) * 100)
        progress_bar.progress(progress)

        name = student.get('Họ và tên', '')
        cccd = student.get('CCCD', '')

        if only_missing:
            has_data = student.get('Tổng km') or student.get('Tổng giờ')
            if has_data:
                skipped_count += 1
                continue

        status_text.text(f"Đang tra cứu: {name} ({idx+1}/{total_students})")

        try:
            results, msg = scraper.search_student("ALL", cccd if cccd else name)
            if results and len(results) > 0:
                best_match = results[0]
                st.session_state.dat_table[idx].update({
                    'Mã học viên': best_match.get('Mã học viên', ''),
                    'CCCD': best_match.get('CCCD', ''),
                    'Ngày sinh': best_match.get('Ngày sinh', ''),
                    'Mã khoá': best_match.get('Mã khoá', ''),
                    'Khóa': best_match.get('Khóa', ''),
                    'Tổng km': best_match.get('Tổng km', ''),
                    'Tổng giờ': best_match.get('Tổng giờ', ''),
                    'Đêm': best_match.get('Đêm', ''),
                    'Phien_ID': best_match.get('Phien_ID', ''),
                    'STĐ': best_match.get('STĐ', '')
                })
                updated_count += 1
                with log_container:
                    st.success(f"✅ {name}: Đã cập nhật")
            else:
                with log_container:
                    st.warning(f"⚠️ {name}: Không tìm thấy ({msg})")
        except Exception as e:
            with log_container:
                st.error(f"❌ {name}: Lỗi - {str(e)}")

        time.sleep(0.5)

    progress_bar.empty()
    status_text.empty()

    save_dat_table()
    return updated_count, skipped_count


def show_dat_main_content_user():
    """
    Main DAT content cho User - từ app_dat.py show_dat_main_content()
    Giữ nguyên toàn bộ UI và chức năng
    """
    # Load dữ liệu từ file
    if not st.session_state.dat_table:
        loaded = load_dat_table()
        if loaded:
            st.session_state.dat_table = loaded

    # === TAB TRA CỨU LẺ ===
    st.markdown("### 🔍 Tra cứu lẻ")

    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        search_query = st.text_input("Nhập CCCD hoặc Tên:", placeholder="VD: 092206004072 hoặc Nguyễn Văn A", key="search_query_user")
    with col2:
        course_options = ["Tất cả các khóa"] + [f"{v} ({k})" for k, v in st.session_state.dat_courses.items() if k != "ALL"]
        selected_course_display = st.selectbox("Chọn khóa học:", course_options, key="search_course_user")
        selected_course = "ALL"
        if selected_course_display != "Tất cả các khóa":
            for k, v in st.session_state.dat_courses.items():
                if f"{v} ({k})" == selected_course_display:
                    selected_course = k
                    break
    with col3:
        st.write("")
        st.write("")
        if st.button("🔎 Tra cứu", type="primary", use_container_width=True, key="btn_search_user"):
            if not search_query.strip():
                st.warning("Vui lòng nhập CCCD hoặc Tên!")
            elif not st.session_state.dat_logged_in:
                st.error("Vui lòng đăng nhập DAT Website trước!")
            else:
                with st.spinner("Đang tra cứu..."):
                    scraper = st.session_state.dat_scraper
                    results, msg = scraper.search_student(selected_course, search_query.strip())
                    if results:
                        st.session_state.dat_search_results = results
                        st.success(f"✅ Tìm thấy {len(results)} kết quả!")
                    else:
                        st.warning(f"⚠️ Không tìm thấy kết quả: {msg}")

    # Hiển thị kết quả tra cứu lẻ
    if st.session_state.dat_search_results:
        with st.expander(f"📥 Kết quả tìm kiếm ({len(st.session_state.dat_search_results)})", expanded=True):
            df_results = pd.DataFrame(st.session_state.dat_search_results)
            st.dataframe(df_results, use_container_width=True)

            # Thêm nút thêm vào bảng DAT
            if st.button("➕ Thêm tất cả vào bảng DAT", type="primary", key="btn_add_all_user"):
                added = 0
                for result in st.session_state.dat_search_results:
                    # Kiểm tra trùng lặp
                    name = result.get('Họ và tên', '')
                    khoa = result.get('Khóa', '')
                    is_dup = False
                    for row in st.session_state.dat_table:
                        if row.get('Họ và tên') == name and row.get('Khóa') == khoa:
                            is_dup = True
                            break

                    if not is_dup:
                        new_row = {
                            'STT': len(st.session_state.dat_table) + 1,
                            'Họ và tên': result.get('Họ và tên', ''),
                            'Mã học viên': result.get('Mã học viên', ''),
                            'CCCD': result.get('CCCD', ''),
                            'Ngày sinh': result.get('Ngày sinh', ''),
                            'Mã khoá': result.get('Mã khoá', ''),
                            'Khóa': result.get('Khóa', ''),
                            'Tổng km': result.get('Tổng km', ''),
                            'Tổng giờ': result.get('Tổng giờ', ''),
                            'Đêm': result.get('Đêm', ''),
                            'STĐ': result.get('STĐ', ''),
                            'Phien_ID': result.get('Phien_ID', ''),
                            'Trạng thái': check_trang_thai_dat(
                                result.get('Khóa', ''),
                                result.get('Tổng km', ''),
                                result.get('Tổng giờ', ''),
                                result.get('Đêm', '')
                            )
                        }
                        st.session_state.dat_table.append(new_row)
                        added += 1

                save_dat_table()
                st.success(f"✅ Đã thêm {added} học viên vào bảng DAT!")
                st.rerun()

            # Tra cứu chi tiết phiên học
            st.markdown("#### 🔍 Xem chi tiết phiên học")
            students_with_phien = [r for r in st.session_state.dat_search_results if r.get('Phien_ID')]

            if students_with_phien:
                options = {f"{r.get('Họ và tên', '')} - {r.get('CCCD', '')}": r.get('Phien_ID') for r in students_with_phien}
                col_p1, col_p2 = st.columns([3, 1])
                with col_p1:
                    selected_student = st.selectbox("Chọn học viên:", list(options.keys()), key="select_phien_user")
                with col_p2:
                    st.write("")
                    st.write("")
                    if st.button("Tra cứu phiên", type="primary", use_container_width=True, key="btn_phien_user"):
                        with st.spinner("Đang tải dữ liệu..."):
                            phien_id = options[selected_student]
                            scraper = st.session_state.get('dat_scraper', DatScraper())
                            df_session, msg = scraper.get_detailed_sessions(phien_id, timeout=60)
                            if not df_session.empty:
                                st.success("✅ Tải thành công!")
                                display_detailed_sessions_ui(df_session)
                            else:
                                st.error(f"❌ Lỗi: {msg}")
            else:
                st.info("Không có dữ liệu ID Phiên học.")

    st.markdown("---")

    # === BẢNG DAT ===
    st.markdown("### 📊 Bảng dữ liệu DAT")

    # Nút thao tác
    col1, col2, col3 = st.columns([2, 1, 1])
    with col1:
        st.caption("💡 Chọn checkbox để xóa dòng, hoặc nhấn nút lấy dữ liệu tự động")
    with col2:
        if st.button("🚀 Lấy dữ liệu DAT", type="primary", use_container_width=True, key="btn_get_dat_user"):
            if not st.session_state.dat_logged_in:
                st.error("Vui lòng đăng nhập DAT Website trước!")
            else:
                with st.spinner("Đang lấy dữ liệu..."):
                    updated, skipped = run_full_dat_lookup_user()
                    if updated > 0:
                        st.success(f"✅ Đã cập nhật {updated} học viên!")
                    else:
                        st.warning("⚠️ Không có dữ liệu mới.")
                    st.rerun()
    with col3:
        if st.button("🗑️ Xóa dòng đã chọn", type="secondary", use_container_width=True, key="btn_del_user"):
            if 'dat_selected_rows' in st.session_state and st.session_state.dat_selected_rows:
                rows_to_delete = sorted(st.session_state.dat_selected_rows, reverse=True)
                for idx in rows_to_delete:
                    if 0 <= idx < len(st.session_state.dat_table):
                        st.session_state.dat_table.pop(idx)

                for i, row in enumerate(st.session_state.dat_table):
                    row['STT'] = i + 1

                save_dat_table()
                st.session_state.dat_selected_rows = []
                st.success(f"✅ Đã xóa {len(rows_to_delete)} dòng!")
                st.rerun()
            else:
                st.warning("⚠️ Vui lòng chọn ít nhất một dòng!")

    # Loại bỏ trùng lặp
    st.session_state.dat_table = deduplicate_dat_table(st.session_state.dat_table)

    # Cập nhật STT và tính Trạng thái
    for i, row in enumerate(st.session_state.dat_table):
        row['STT'] = i + 1
        khoa = str(row.get('Khóa', '')).strip()
        tong_km = row.get('Tổng km', '')
        tong_gio = row.get('Tổng giờ', '')
        dem = row.get('Đêm', '')
        row['Trạng thái'] = check_trang_thai_dat(khoa, tong_km, tong_gio, dem)

    # Hiển thị bảng
    if st.session_state.dat_table:
        dat_table_for_df = []
        for row in st.session_state.dat_table:
            if isinstance(row, dict):
                row_copy = {}
                for key, value in row.items():
                    if pd.isna(value) or value is None:
                        row_copy[key] = ''
                    else:
                        row_copy[key] = str(value).strip()
                dat_table_for_df.append(row_copy)

        df_dat = pd.DataFrame(dat_table_for_df)

        required_columns = ['STT', 'Họ và tên', 'Mã học viên', 'CCCD', 'Mã khoá', 'Ngày sinh', 'Khóa', 'Tổng km', 'Tổng giờ', 'Đêm', 'Trạng thái']
        for col in required_columns:
            if col not in df_dat.columns:
                df_dat[col] = ''
            else:
                df_dat[col] = df_dat[col].astype(str).replace('nan', '').replace('None', '')

        if '🗑️' not in df_dat.columns:
            df_dat.insert(0, '🗑️', False)
        else:
            df_dat['🗑️'] = df_dat['🗑️'].astype(bool)

        df_dat = df_dat[['🗑️'] + required_columns]

        column_config = {
            '🗑️': st.column_config.CheckboxColumn('🗑️', help="Chọn để xóa", default=False, width="small"),
            'STT': st.column_config.TextColumn('STT', disabled=True, width="small"),
            'Họ và tên': st.column_config.TextColumn('Họ và tên', width="medium"),
            'Mã học viên': st.column_config.TextColumn('Mã học viên', width="small"),
            'CCCD': st.column_config.TextColumn('CCCD', width="medium"),
            'Mã khoá': st.column_config.TextColumn('Mã khoá', width="small"),
            'Ngày sinh': st.column_config.TextColumn('Ngày sinh', width="small"),
            'Khóa': st.column_config.TextColumn('Khóa', width="medium"),
            'Tổng km': st.column_config.TextColumn('Tổng km', width="small"),
            'Tổng giờ': st.column_config.TextColumn('Tổng giờ', width="small"),
            'Đêm': st.column_config.TextColumn('Đêm', width="small"),
            'Trạng thái': st.column_config.TextColumn('Trạng thái', disabled=True, width="medium")
        }

        edited_df = st.data_editor(
            df_dat,
            column_config=column_config,
            use_container_width=True,
            num_rows="dynamic",
            height=400,
            key="dat_table_editor_user"
        )

        # Xử lý xóa dòng
        if '🗑️' in edited_df.columns:
            rows_to_delete = []
            for idx, row in edited_df.iterrows():
                if pd.notna(row['🗑️']) and row['🗑️'] == True:
                    rows_to_delete.append(idx)
            st.session_state.dat_selected_rows = rows_to_delete
            if rows_to_delete:
                st.info(f"📌 Đã chọn {len(rows_to_delete)} dòng. Nhấn nút '🗑️ Xóa dòng đã chọn' để xóa.")

        # Cập nhật dữ liệu
        if not edited_df.empty:
            df_without_checkbox = edited_df.drop(columns=['🗑️']) if '🗑️' in edited_df.columns else edited_df
            updated_table = []
            for _, row in df_without_checkbox.iterrows():
                row_dict = {}
                for col in required_columns:
                    value = row.get(col, '')
                    row_dict[col] = str(value).strip() if pd.notna(value) else ''

                khoa = row_dict.get('Khóa', '')
                tong_km = row_dict.get('Tổng km', '')
                tong_gio = row_dict.get('Tổng giờ', '')
                dem = row_dict.get('Đêm', '')
                row_dict['Trạng thái'] = check_trang_thai_dat(khoa, tong_km, tong_gio, dem)
                updated_table.append(row_dict)

            updated_table = deduplicate_dat_table(updated_table)
            for i, row in enumerate(updated_table):
                row['STT'] = i + 1

            st.session_state.dat_table = updated_table
            save_dat_table()
    else:
        st.info("Chưa có dữ liệu. Hãy tra cứu và thêm học viên!")

    # === TRA CỨU CHI TIẾT PHIÊN HỌC TỪ BẢNG ===
    st.markdown("---")
    st.markdown("### 🔍 Tra cứu chi tiết phiên học từ bảng")

    students_with_phien = [row for row in st.session_state.dat_table if row.get('Phien_ID')]

    if students_with_phien:
        options = {f"{r.get('STT')}. {r.get('Họ và tên')} - {r.get('CCCD')} (Khóa: {r.get('Khóa')})": r.get('Phien_ID') for r in students_with_phien}

        col_phien1, col_phien2 = st.columns([3, 1])
        with col_phien1:
            selected_student = st.selectbox("Chọn học viên:", list(options.keys()), key="phien_select_user")
        with col_phien2:
            st.write("")
            st.write("")
            if st.button("Tra cứu phiên học", type="primary", use_container_width=True, key="btn_phien_table_user"):
                with st.spinner("Đang tải dữ liệu..."):
                    phien_id = options[selected_student]
                    scraper = DatScraper()
                    df_session, msg = scraper.get_detailed_sessions(phien_id, timeout=60)
                    if not df_session.empty:
                        st.success("✅ Tải dữ liệu thành công!")
                        display_detailed_sessions_ui(df_session)
                    else:
                        st.error(f"❌ Lỗi: {msg}")
    elif st.session_state.dat_table:
        st.info("ℹ️ Chưa có ID phiên học. Hãy 'Lấy dữ liệu DAT' để trích xuất dữ liệu.")


# ============================================
# CẬP NHẬT show_user_interface ĐẦY ĐỦ
# ============================================

def show_user_interface_full():
    """
    Phiên bản đầy đủ của show_user_interface với tất cả tính năng DAT
    Thay thế cho show_user_interface() cũ
    """
    # Initialize DAT session state
    init_dat_session_state()

    # Sidebar cho User
    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #059669 0%, #10b981 100%);
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 1rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(16, 185, 129, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🟢 User: {st.session_state.user}</h3>
        </div>
        """, unsafe_allow_html=True)

        # DAT Connection Section
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%);
                    padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem;
                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                    border: 1px solid rgba(59, 130, 246, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🌐 Kết nối DAT</h3>
        </div>
        """, unsafe_allow_html=True)

        if st.button("🔗 Đăng nhập DAT Website", type="primary", use_container_width=True, key="btn_dat_login_user"):
            with st.spinner("Đang kết nối tới hệ thống DAT..."):
                if st.session_state.dat_scraper is None:
                    st.session_state.dat_scraper = DatScraper()
                scraper = st.session_state.dat_scraper
                success, msg = scraper.login()
                if success:
                    st.session_state.dat_logged_in = True
                    st.session_state.dat_courses.update(scraper.get_courses())
                    st.success("✅ Đã kết nối tới hệ thống DAT")
                    st.rerun()
                else:
                    st.error(f"❌ Không thể kết nối: {msg}")

        if st.session_state.dat_logged_in:
            st.info("💡 Đã kết nối hệ thống DAT")

            col1, col2 = st.columns(2)
            with col1:
                if st.button("🚀 Kiểm Nhanh", use_container_width=True, key="btn_fast_user"):
                    if not st.session_state.dat_table:
                        st.warning("Bảng DAT trống.")
                    else:
                        updated, skipped = run_full_dat_lookup_user(only_missing=True)
                        if updated > 0:
                            st.success(f"✅ Cập nhật {updated} học viên.")
                        st.rerun()

            with col2:
                if st.button("🔄 Kiểm Tất cả", use_container_width=True, key="btn_all_user"):
                    if not st.session_state.dat_table:
                        st.warning("Bảng DAT trống.")
                    else:
                        updated, skipped = run_full_dat_lookup_user(only_missing=False)
                        if updated > 0:
                            st.success(f"✅ Cập nhật {updated} học viên.")
                        st.rerun()

        st.markdown("---")

        if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True, key="btn_logout_user"):
            logout()
            st.rerun()

    # Main Content Header
    user_display = st.session_state.user
    st.markdown(f"""
    <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
                padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;
                box-shadow: 0 4px 6px rgba(0,0,0,0.4);
                border: 1px solid rgba(71, 85, 105, 0.5);">
        <div style="display: flex; justify-content: space-between; align-items: center;">
            <div>
                <h1 style="color: #e2e8f0; margin: 0; font-size: 1.8rem; font-weight: 700;">
                    📋 Tra cứu DAT
                </h1>
                <p style="color: #94a3b8; margin: 0.3rem 0 0 0; font-size: 0.9rem;">
                    Hệ thống tra cứu thông tin học viên DAT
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

    # Hiển thị nội dung chính DAT
    show_dat_main_content_user()

    # Session status
    st.markdown("---")
    if st.session_state.login_time:
        elapsed = (datetime.datetime.now() - st.session_state.login_time).seconds // 60
        st.caption(f"⏱️ Phiên đăng nhập: {elapsed} phút")


# ============================================
# MAIN ENTRY POINT - CẬP NHẬT
# ============================================

def main_updated():
    """
    Main application entry point - phiên bản cập nhật
    Sử dụng show_user_interface_full() cho user thay vì show_user_interface() cũ
    """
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
            # Sử dụng phiên bản đầy đủ cho user
            show_user_interface_full()

    # Show footer
    show_footer()


# ============================================
# WRAPPER FUNCTIONS FOR APP.PY AND APP_DAT.PY
# ============================================

def run_full_app_py():
    """
    Wrapper function to run full app.py interface for admin.
    This contains all admin functionality from app.py.
    """
    # Import additional modules needed by app.py
    import concurrent.futures
    from functools import lru_cache
    
    # Functions from app.py
    def app_display_detailed_sessions_ui(df_session):
        """Copy from app.py - display_detailed_sessions_ui"""
        if df_session.empty:
            st.info("Không có dữ liệu phiên học nào.")
            return
            
        st.markdown(f"**Tổng số phiên học:** {len(df_session)}")
        
        st.markdown("""
        <style>
        .session-card { background-color: var(--secondary-background-color); color: var(--text-color);
            border-top: 4px solid var(--primary-color); border-radius: 10px; padding: 16px;
            margin-bottom: 16px; box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1); }
        .session-card:hover { transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1); }
        .session-card.invalid { border-top-color: #ef4444; }
        .session-header { display: flex; justify-content: space-between; align-items: center;
            margin-bottom: 12px; padding-bottom: 8px; border-bottom: 1px solid rgba(128, 128, 128, 0.2);
            font-size: 1.1em; font-weight: 700; }
        .session-body { display: grid; grid-template-columns: 1fr 1fr; gap: 12px;
            margin-bottom: 8px; font-size: 0.95em; }
        .badge-valid { background-color: rgba(16, 185, 129, 0.15); color: #10b981;
            border: 1px solid rgba(16, 185, 129, 0.3); padding: 4px 12px; border-radius: 20px;
            font-size: 0.85em; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
        .badge-invalid { background-color: rgba(239, 68, 68, 0.15); color: #ef4444;
            border: 1px solid rgba(239, 68, 68, 0.3); padding: 4px 12px; border-radius: 20px;
            font-size: 0.85em; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em; }
        .note-box { margin-top: 12px; padding: 10px 14px; border-radius: 6px;
            background-color: rgba(128, 128, 128, 0.05); border-left: 4px solid #6b7280; font-size: 0.9em; }
        .note-error { background-color: rgba(239, 68, 68, 0.05); border-left-color: #ef4444; color: #ef4444; }
        </style>
        """, unsafe_allow_html=True)
        
        st.markdown('<div class="sessions-container" style="max-height: 550px; overflow-y: auto; padding-right: 12px; padding-top: 5px;">', unsafe_allow_html=True)
        
        for idx, row in df_session.iterrows():
            tt = str(row.get('TT', '')).strip()
            if tt == '1':
                status_text, card_class, badge_class = 'Hợp lệ', "session-card", "badge-valid"
            elif tt == '0':
                status_text, card_class, badge_class = 'Không hợp lệ', "session-card invalid", "badge-invalid"
            else:
                status_text, card_class, badge_class = f"Lỗi ({tt})", "session-card invalid", "badge-invalid"
                
            nd = str(row.get('N/D', '')).strip()
            nd_html = f"<div class='note-box'>📸 <b>Tỷ lệ nhận diện:</b> {nd}</div>" if nd and nd not in ['None', 'nan'] else ""
                
            dn_full = str(row.get('Thời Gian ĐN', '')).strip()
            dn_time = dn_full[:19] if len(dn_full) >= 19 else dn_full
            note_text = dn_full[19:].strip() if len(dn_full) > 19 else ""
            if note_text.startswith("-"): note_text = note_text[1:].strip()
            note_html = f"<div class='note-box note-error'>⚠️ <b>Vi phạm:</b> {note_text}</div>" if note_text else ""
                
            card_html = f'''<div class="{card_class}">
<div class="session-header"><span>🚘 Phiên {idx + 1}</span><span class="{badge_class}">{status_text}</span></div>
<div class="session-body"><span title="Thời gian đăng nhập">🕒 ĐN: <b>{dn_time}</b></span><span title="Thời gian đăng xuất">🚪 ĐX: <b>{row.get('Thời Gian ĐX', '')}</b></span></div>
<div class="session-body"><span title="Tổng thời gian">⏱️ TTG: <b>{row.get('Tổng TG', '')}</b></span><span title="Tổng quãng đường">📏 TQĐ: <b>{row.get('Tổng QĐ', '')}</b></span></div>{nd_html}{note_html}</div>'''
            
            st.markdown(card_html, unsafe_allow_html=True)
            
        st.markdown('</div>', unsafe_allow_html=True)

    def app_run_full_dat_lookup(only_missing=False):
        """Copy from app.py - run_full_dat_lookup"""
        if not st.session_state.dat_table:
            return 0, 0
            
        total_students = len(st.session_state.dat_table)
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)
        
        updated_count = skipped_count = 0
        failed_details = []
        log_messages = []
        
        if 'dat_scraper' not in st.session_state:
            st.session_state.dat_scraper = DatScraper()
        scraper = st.session_state.dat_scraper
        
        if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False):
            success, msg = scraper.login()
            if success:
                st.session_state.dat_logged_in = True
            else:
                st.warning(f"Lỗi đăng nhập DAT trước khi tra cứu: {msg}")
                return 0, 0
                
        if not scraper.courses: scraper.get_courses()
        
        tasks = []
        for i, row in enumerate(st.session_state.dat_table):
            if not isinstance(row, dict): continue
            cccd = str(row.get('CCCD', '')).strip()
            name = str(row.get('Họ và tên', '')).strip()
            
            if only_missing:
                km = str(row.get('Tổng km', '')).strip()
                gio = str(row.get('Tổng giờ', '')).strip()
                if (km and km not in ['0', '0.0']) or (gio and gio not in ['0', '0.0']):
                    skipped_count += 1
                    continue
                    
            if cccd or name:
                tasks.append({'index': i, 'row': row, 'cccd': cccd, 'name': name,
                    'birth_date': str(row.get('Ngày sinh', '')).strip(),
                    'khoa_short': str(row.get('Khóa', '')).strip()})
                
        processed_count = skipped_count
        
        def fetch_task(task_data):
            display_name = task_data['name'] if task_data['name'] else task_data['cccd']
            fetched_data, err = fetch_dat_for_student_bg(
                task_data['cccd'], task_data['name'], task_data['khoa_short'], task_data['birth_date'], scraper=scraper)
            return task_data, display_name, fetched_data, err

        progress_bar.progress(processed_count / total_students if total_students > 0 else 0)
        
        if tasks:
            with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
                future_to_task = {executor.submit(fetch_task, t): t for t in tasks}
                for future in concurrent.futures.as_completed(future_to_task):
                    task_data, display_name, fetched_data, err = future.result()
                    processed_count += 1
                    row = task_data['row']
                    status_text.text(f"Đang kiểm DAT: {display_name} ({processed_count}/{total_students})")
                    
                    if fetched_data:
                        row.update({'Họ và tên': fetched_data.get('Họ và tên', task_data['name']),
                            'CCCD': fetched_data.get('CCCD', task_data['cccd']),
                            'Ngày sinh': fetched_data.get('Ngày sinh', task_data['birth_date']),
                            'Mã học viên': fetched_data.get('Mã học viên', ''),
                            'Tổng km': fetched_data.get('Tổng km', '0'),
                            'Tổng giờ': fetched_data.get('Tổng giờ', '0'),
                            'Đêm': fetched_data.get('Đêm', '0')})
                        if fetched_data.get('Mã khoá'): row['Mã khoá'] = fetched_data['Mã khoá']
                        if fetched_data.get('Khóa') and fetched_data.get('Khóa') != '.': row['Khóa'] = fetched_data['Khóa']
                        khoa = str(row.get('Khóa', '')).strip()
                        row['Trạng thái'] = check_trang_thai_dat(khoa, row['Tổng km'], row['Tổng giờ'], row['Đêm'])
                        updated_count += 1
                        log_messages.append(f"✅ {display_name}: Thành công")
                    else:
                        failed_details.append({'name': display_name, 'cccd': task_data['cccd'], 'error': err})
                        log_messages.append(f"❌ {display_name}: {err}")
                        
                    log_container.text("\n".join(log_messages[-10:]))
                    progress_bar.progress(processed_count / total_students)
                    
        status_text.empty()
        progress_bar.empty()
        
        if updated_count > 0:
            save_dat_table()
            if 'dat_table_editor' in st.session_state: del st.session_state['dat_table_editor']
                
        if failed_details:
            with st.expander(f"⚠️ Chi tiết {len(failed_details)} học viên không cập nhật được", expanded=only_missing == False):
                for item in failed_details[:50]: st.write(f"- **{item['name']}** ({item['cccd']}): {item['error']}")
                if len(failed_details) > 50: st.write(f"... và {len(failed_details) - 50} học viên khác.")
                st.info("💡 Mẹo: Nếu báo 'Không tìm thấy', hãy kiểm tra CCCD hoặc Tên có đúng với trên website không.")
                
        return updated_count, skipped_count

    def app_sync_sheet1_to_sheet2():
        """Copy from app.py - sync_sheet1_to_sheet2"""
        if not st.session_state.student_table:
            if st.session_state.dat_table:
                st.session_state.dat_table = []
                save_dat_table()
                st.rerun()
            return

        if 'dat_deleted_keys' not in st.session_state: st.session_state.dat_deleted_keys = set()

        s1_cccd_map, s1_name_khoa_map = {}, {}
        for s in st.session_state.student_table:
            cccd = normalize_cccd(s.get('CCCD', ''))
            name = normalize_name(s.get('Họ và tên', ''))
            khoa = str(s.get('Khoá', '')).strip()
            if cccd: s1_cccd_map[cccd] = s
            if name and khoa: s1_name_khoa_map[f"{name}_{khoa}"] = s

        final_dat_table = []
        changed = False
        
        for row in st.session_state.dat_table:
            cccd = normalize_cccd(row.get('CCCD', ''))
            name = normalize_name(row.get('Họ và tên', ''))
            khoa = str(row.get('Khóa', '')).strip()
            exists_in_s1 = (cccd and cccd in s1_cccd_map) or (name and khoa and f"{name}_{khoa}" in s1_name_khoa_map)
            if exists_in_s1: final_dat_table.append(row)
            else: changed = True

        dat_cccd_set = {normalize_cccd(r.get('CCCD', '')) for r in final_dat_table if normalize_cccd(r.get('CCCD', ''))}
        dat_name_khoa_set = {f"{normalize_name(r.get('Họ và tên', ''))}_{str(r.get('Khóa', '')).strip()}" for r in final_dat_table}

        for s in st.session_state.student_table:
            cccd = normalize_cccd(s.get('CCCD', ''))
            name = normalize_name(s.get('Họ và tên', ''))
            khoa = str(s.get('Khoá', '')).strip()
            if not name and not cccd: continue
            key = f"{name}_{khoa}"
            if key in st.session_state.dat_deleted_keys: continue
            is_in_dat = (cccd and cccd in dat_cccd_set) or (name and khoa and f"{name}_{khoa}" in dat_name_khoa_set)
            if not is_in_dat:
                new_row = {'STT': len(final_dat_table) + 1, 'Họ và tên': s.get('Họ và tên', ''), 'Mã học viên': '',
                    'CCCD': s.get('CCCD', ''), 'Ngày sinh': s.get('Ngày sinh', ''), 'Mã khoá': '', 'Khóa': khoa,
                    'Tổng km': '', 'Tổng giờ': '', 'Đêm': '', 'Trạng thái': 'Không đạt'}
                final_dat_table.append(new_row)
                if cccd: dat_cccd_set.add(cccd)
                if name and khoa: dat_name_khoa_set.add(f"{name}_{khoa}")
                changed = True

        for i, row in enumerate(final_dat_table): row['STT'] = i + 1
            
        if changed:
            st.session_state.dat_table = final_dat_table
            save_dat_table()
            st.info("🔄 Phát hiện thay đổi học viên, đang tự động kiểm DAT lại tất cả...")
            updated, skipped = app_run_full_dat_lookup()
            if updated > 0: st.success(f"✅ Đã tự động cập nhật DAT cho {updated} học viên.")
            st.rerun()

    # ===== APP.PY MAIN UI =====
    init_session_state()
    apply_custom_styles()
    show_header()
    
    # Sidebar content from app.py
    with st.sidebar:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem; box-shadow: 0 2px 4px rgba(0,0,0,0.4);"><h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">📁 Quản lý File</h3></div>
        """, unsafe_allow_html=True)
        
        uploaded_files = st.file_uploader("➕ Thêm file dữ liệu (.xls, .xlsx)", type=["xls", "xlsx"], accept_multiple_files=True, key="admin_uploader")
        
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
                                    st.session_state.combined_df = combine_dataframes(st.session_state.dataframes, existing_df=st.session_state.combined_df)
                                    if st.session_state.combined_df is not None: save_combined_df(st.session_state.combined_df)
                                    check_and_auto_sync()
                                    st.success(f"✅ Đã tải: {uploaded_file.name}")
                                    st.rerun()
                        except Exception as e: st.error(f"Lỗi khi tải file {uploaded_file.name}: {e}")

        if st.session_state.dataframes:
            with st.expander("📋 Danh sách file đã tải", expanded=True):
                for fn in list(st.session_state.dataframes.keys()):
                    col_f1, col_f2 = st.columns([4, 1])
                    with col_f1: st.caption(f"📎 {fn}")
                    with col_f2:
                        if st.button("🗑️", key=f"del_{fn}"):
                            if delete_saved_file(fn):
                                del st.session_state.dataframes[fn]
                                if st.session_state.dataframes:
                                    st.session_state.combined_df = combine_dataframes(st.session_state.dataframes, existing_df=None)
                                    if st.session_state.combined_df is not None: save_combined_df(st.session_state.combined_df)
                                else: st.session_state.combined_df = None
                                check_and_auto_sync()
                                st.rerun()
        
        st.markdown("---")
        
        with st.expander("⚙️ Cấu hình & Đồng bộ", expanded=False):
            st.markdown("### 🔑 OpenAI API Key")
            api_key_input = st.text_input("Nhập OpenAI API Key", value=st.session_state.get("openai_api_key", ""), type="password")
            if api_key_input: st.session_state["openai_api_key"] = api_key_input
            
            sync_enabled = st.checkbox("Bật đồng bộ tự động", value=st.session_state.sync_config['sync_enabled'])
            st.session_state.sync_config['sync_enabled'] = sync_enabled
            
            if st.session_state.sync_config['sync_enabled']:
                col_sync1, col_sync2 = st.columns(2)
                with col_sync1:
                    if st.button("🔄 Đồng bộ lên Cloud", type="primary", use_container_width=True):
                        with st.spinner("Đang đồng bộ..."):
                            save_student_table()
                            sync_info = {'timestamp': datetime.datetime.now().isoformat(),
                                'student_table_count': len(st.session_state.student_table),
                                'files_count': len(st.session_state.dataframes),
                                'has_combined': st.session_state.combined_df is not None}
                            with open(os.path.join(BACKUP_DIR, "sync_info.json"), 'w', encoding='utf-8') as f:
                                json.dump(sync_info, f, ensure_ascii=False, indent=2)
                            st.success("✅ Đã đồng bộ!")
                            st.session_state.sync_config['last_sync'] = datetime.datetime.now().isoformat()
                
                with col_sync2:
                    if st.button("⬇️ Đồng bộ từ Cloud", type="secondary", use_container_width=True):
                        with st.spinner("Đang tải dữ liệu..."):
                            if os.path.exists(os.path.join(BACKUP_DIR, "sync_info.json")):
                                saved_table = load_student_table()
                                if saved_table:
                                    st.session_state.student_table = saved_table
                                    st.success("✅ Đã tải dữ liệu!")
                                    st.rerun()
                                else: st.warning("Không tìm thấy dữ liệu")
                            else: st.warning("Chưa có file đồng bộ")
        
        if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
            logout()
            st.rerun()

    # Main content tabs
    tab0, tab1, tab2 = st.tabs(["Bảng Thông tin", "Tổng hợp", "Báo cáo"])
    
    # Tab 0: Student Info
    with tab0:
        sheet1_tab, sheet2_tab = st.tabs(["Thông tin Học viên (Sheet 1)", "DAT (Sheet 2)"])
        
        with sheet1_tab:
            st.markdown("""<div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;"><h2 style="color: white; margin: 0; font-size: 1.5rem;">👥 Thông tin Học viên</h2></div>""", unsafe_allow_html=True)
            
            if len(st.session_state.student_table) == 0:
                saved_table = load_student_table()
                if saved_table and len(saved_table) > 0: st.session_state.student_table = saved_table
                else: st.session_state.student_table = [{'STT': 1, 'Họ và tên': '', 'Khoá': '', 'Ngày sinh': '', 'CCCD': '', 'Địa chỉ': '', 'Thầy': ''}]
            
            if st.session_state.combined_df is not None: col_mapping = map_column_names(st.session_state.combined_df)
            
            edited_df = st.data_editor(pd.DataFrame(st.session_state.student_table), num_rows="dynamic", use_container_width=True, height=500, key="student_editor")
            
            if st.button("💾 Lưu thay đổi", type="primary"):
                st.session_state.student_table = edited_df.to_dict('records')
                save_student_table()
                st.success("✅ Đã lưu!")
        
        with sheet2_tab:
            st.markdown("""<div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;"><h2 style="color: #e2e8f0; margin: 0; font-size: 1.5rem;">📋 DAT (Sheet 2)</h2></div>""", unsafe_allow_html=True)
            
            if not st.session_state.dat_table or len(st.session_state.dat_table) == 0:
                loaded_dat = load_dat_table()
                if loaded_dat and len(loaded_dat) > 0: st.session_state.dat_table = loaded_dat
                elif st.session_state.student_table:
                    st.session_state.dat_table = []
                    for student in st.session_state.student_table:
                        if isinstance(student, dict):
                            st.session_state.dat_table.append({'STT': len(st.session_state.dat_table) + 1, 'Họ và tên': student.get('Họ và tên', ''),
                                'Mã học viên': '', 'CCCD': student.get('CCCD', ''), 'Ngày sinh': student.get('Ngày sinh', ''), 'Mã khoá': '',
                                'Khóa': student.get('Khoá', ''), 'Tổng km': '', 'Tổng giờ': '', 'Đêm': '', 'Trạng thái': 'Không đạt'})
            
            app_sync_sheet1_to_sheet2()
            
            col1, col2 = st.columns([2, 1])
            with col1: st.caption("💡 Chọn checkbox để xóa dòng")
            with col2:
                if st.button("🚀 Kiểm DAT Tất cả", type="primary"):
                    updated, skipped = app_run_full_dat_lookup()
                    if updated > 0: st.success(f"✅ Cập nhật {updated} học viên.")
                    st.rerun()
            
            if st.session_state.dat_table:
                df_dat = pd.DataFrame(st.session_state.dat_table)
                if '🗑️' not in df_dat.columns: df_dat.insert(0, '🗑️', False)
                edited_dat = st.data_editor(df_dat, use_container_width=True, height=400, key="dat_editor")
                
                rows_to_delete = [idx for idx, row in edited_dat.iterrows() if row.get('🗑️', False)]
                if rows_to_delete:
                    for idx in sorted(rows_to_delete, reverse=True):
                        if idx < len(st.session_state.dat_table): st.session_state.dat_table.pop(idx)
                    for i, row in enumerate(st.session_state.dat_table): row['STT'] = i + 1
                    save_dat_table()
                    st.success(f"Đã xóa {len(rows_to_delete)} dòng!")
                    st.rerun()
    
    # Tab 1: Combined Data
    with tab1:
        st.markdown("""<div style="background: linear-gradient(135deg, #059669 0%, #10b981 50%, #34d399 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;"><h2 style="color: white; margin: 0; font-size: 1.5rem;">📊 Tổng hợp Dữ liệu</h2></div>""", unsafe_allow_html=True)
        
        if st.session_state.combined_df is not None:
            st.success(f"✅ Tổng hợp từ {len(st.session_state.dataframes)} file")
            st.dataframe(st.session_state.combined_df, use_container_width=True, height=500)
            
            col1, col2 = st.columns(2)
            with col1:
                if st.button("📥 Xuất Excel", use_container_width=True):
                    output = BytesIO()
                    st.session_state.combined_df.to_excel(output, index=False, engine='openpyxl')
                    output.seek(0)
                    st.download_button(label="📥 Tải xuống Excel", data=output,
                        file_name=f"Tong_hop_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        else: st.info("ℹ️ Chưa có dữ liệu. Vui lòng tải lên file Excel ở sidebar.")
    
    # Tab 2: Reports
    with tab2:
        st.markdown("""<div style="background: linear-gradient(135deg, #7c3aed 0%, #8b5cf6 50%, #a78bfa 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;"><h2 style="color: white; margin: 0; font-size: 1.5rem;">📈 Báo cáo</h2></div>""", unsafe_allow_html=True)
        st.info("📊 Báo cáo thống kê")
        
        if st.session_state.combined_df is not None:
            col1, col2, col3 = st.columns(3)
            with col1: st.metric("Tổng số học viên", len(st.session_state.combined_df))
            with col2: st.metric("Số file đã tải", len(st.session_state.dataframes))
            with col3: st.metric("Cột dữ liệu", len(st.session_state.combined_df.columns))


# ============================================
# KẾT THÚC PHẦN BỔ SUNG
# ============================================


if __name__ == "__main__":
    main()

