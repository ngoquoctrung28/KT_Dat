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
# KẾT THÚC PHẦN BỔ SUNG
# ============================================

if __name__ == "__main__":
    main()

import streamlit as st
import pandas as pd
import os
from io import BytesIO
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import zipfile
import re
import json
import time
from functools import lru_cache

# Import custom modules
from styles import apply_custom_styles
from config_utils import init_session_state, setup_page_config
from data_manager import (
    save_student_table, save_dat_table, save_lt_table, save_cabin_table,
    save_dat_table_1, save_dat_table_2, save_lt_table_2, save_cabin_table_2,
    load_dat_table, load_lt_table, load_cabin_table,
    load_dat_table_1, load_dat_table_2, load_lt_table_2, load_cabin_table_2,
    load_from_data_xlsx,
    save_combined_excel, cleanup_duplicates_in_data_xlsx, delete_saved_file,
    save_file_to_disk, load_excel_file, combine_dataframes,
    check_and_auto_sync, save_dat_excel_file, load_dat_excel_info,
    get_saved_dat_excel_path, save_combined_df, save_exported_data,
    load_student_table, load_latest_combined_df,
    UPLOADED_FILES_DIR, BACKUP_DIR, 
    STUDENT_TABLE_FILE, DAT_TABLE_FILE, LT_TABLE_FILE, CABIN_TABLE_FILE,
    DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE
)
from excel_processor import (
    check_trang_thai_dat, 
    normalize_cccd, compare_cccd, normalize_date, 
    map_khoa_from_dat_to_sheet1, match_dat_record, is_valid_excel_file,
    export_to_excel, export_to_csv, normalize_file_name,
    export_combined_report_excel
)
from ai_utils import (
    get_openai_client, normalize_name, normalize_name_with_ai,
    fuzzy_match_names_with_ai, optimize_sync_with_ai,
    is_dat_row_matched_with_sheet1, fetch_dat_for_student_bg,
    capitalize_words, check_duplicate_student, check_khoa_exists,
    find_student_info_by_file, map_column_names, get_value_from_row,
    deduplicate_dat_table, deduplicate_student_table
)
from ui_components import show_header, show_stats_card, show_footer, paginate_dataframe
from dat_utils import DatScraper

import concurrent.futures

def display_detailed_sessions_ui(df_session):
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
        border-top-color: #ef4444; /* Tailwind red-500 */
    }
    .session-card.warning {
        border-top-color: #f59e0b; /* Tailwind amber-500 */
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
        color: #10b981; /* emerald-500 */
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
    
    # Cấu trúc container bao ngoài để có scrollbar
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
            
        # Render từng thẻ độc lập
        card_html = f'''<div class="{card_class}">
<div class="session-header"><span>🚘 Phiên {idx + 1}</span><span class="{badge_class}">{status_text}</span></div>
<div class="session-body"><span title="Thời gian đăng nhập">🕒 ĐN: <b>{dn_time}</b></span><span title="Thời gian đăng xuất">🚪 ĐX: <b>{row.get('Thời Gian ĐX', '')}</b></span></div>
<div class="session-body"><span title="Tổng thời gian">⏱️ TTG: <b>{row.get('Tổng TG', '')}</b></span><span title="Tổng quãng đường">📏 TQĐ: <b>{row.get('Tổng QĐ', '')}</b></span></div>{nd_html}{note_html}</div>'''
        
        st.markdown(card_html, unsafe_allow_html=True)
        
    st.markdown('</div>', unsafe_allow_html=True)

def run_full_dat_lookup(only_missing=False):
    """Tra cứu DAT cho toàn bộ học viên trong bảng DAT sử dụng đa luồng (ThreadPoolExecutor)"""
    if not st.session_state.dat_table:
        return 0
        
    total_students = len(st.session_state.dat_table)
    progress_bar = st.progress(0)
    status_text = st.empty()
    log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)
    
    updated_count = 0
    skipped_count = 0
    failed_details = []
    log_messages = []
    
    # Chuẩn bị scraper trước (đăng nhập và lấy session) ở luồng chính
    if 'dat_scraper' not in st.session_state:
        st.session_state.dat_scraper = DatScraper()
    scraper = st.session_state.dat_scraper
    
    if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False):
        success, msg = scraper.login()
        if success:
            st.session_state.dat_logged_in = True
        else:
            st.warning(f"Lỗi đăng nhập DAT trước khi tra cứu: {msg}")
            return 0
            
    # Lấy luôn danh sách khóa học ở thread chính để cache
    if not scraper.courses:
         scraper.get_courses()
    
    # Chọn ra các học viên cần tra cứu
    tasks = []
    for i, row in enumerate(st.session_state.dat_table):
        if not isinstance(row, dict): continue
        
        cccd = str(row.get('CCCD', '')).strip()
        name = str(row.get('Họ và tên', '')).strip()
        
        if only_missing:
            km = str(row.get('Tổng km', '')).strip()
            gio = str(row.get('Tổng giờ', '')).strip()
            if (km and km != '0' and km != '0.0') or (gio and gio != '0' and gio != '0.0'):
                skipped_count += 1
                continue
                
        if cccd or name:
            tasks.append({
                'index': i,
                'row': row,
                'cccd': cccd,
                'name': name,
                'birth_date': str(row.get('Ngày sinh', '')).strip(),
                'khoa_short': str(row.get('Khóa', '')).strip()
            })
            
    # Xử lý theo đa luồng
    processed_count = skipped_count
    
    def fetch_task(task_data):
        """Hàm thực thi cho mỗi thread."""
        display_name = task_data['name'] if task_data['name'] else task_data['cccd']
        fetched_data, err = fetch_dat_for_student_bg(
            task_data['cccd'], 
            task_data['name'], 
            task_data['khoa_short'], 
            task_data['birth_date'],
            scraper=scraper # Dùng chung scraper
        )
        return task_data, display_name, fetched_data, err

    progress_bar.progress(processed_count / total_students if total_students > 0 else 0)
    
    if tasks:
        # Số luồng (workers): 5 (Vừa đủ nhanh, không làm nghẽn server DAT)
        MAX_WORKERS = 5
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            # Gửi task vào pool
            future_to_task = {executor.submit(fetch_task, t): t for t in tasks}
            
            for future in concurrent.futures.as_completed(future_to_task):
                task_data, display_name, fetched_data, err = future.result()
                processed_count += 1
                row = task_data['row']
                
                status_text.text(f"Đang kiểm DAT: {display_name} ({processed_count}/{total_students})")
                
                if fetched_data:
                    # Update row data in place
                    row['Họ và tên'] = fetched_data.get('Họ và tên', task_data['name'])
                    row['CCCD'] = fetched_data.get('CCCD', task_data['cccd'])
                    row['Ngày sinh'] = fetched_data.get('Ngày sinh', task_data['birth_date'])
                    row['Mã học viên'] = fetched_data.get('Mã học viên', '')
                    row['Tổng km'] = fetched_data.get('Tổng km', '0')
                    row['Tổng giờ'] = fetched_data.get('Tổng giờ', '0')
                    row['Đêm'] = fetched_data.get('Đêm', '0')
                    if fetched_data.get('Mã khoá'):
                        row['Mã khoá'] = fetched_data['Mã khoá']
                        
                    if fetched_data.get('Khóa') and fetched_data.get('Khóa') != '.':
                        row['Khóa'] = fetched_data['Khóa']
                    
                    khoa = str(row.get('Khóa', '')).strip()
                    row['Trạng thái'] = check_trang_thai_dat(
                        khoa, row['Tổng km'], row['Tổng giờ'], row['Đêm']
                    )
                    updated_count += 1
                    log_messages.append(f"✅ {display_name}: Thành công")
                else:
                    failed_details.append({'name': display_name, 'cccd': task_data['cccd'], 'error': err})
                    log_messages.append(f"❌ {display_name}: {err}")
                    
                # Chỉ hiển thị 10 log gần nhất để giao diện không bị giật lag
                log_container.text("\n".join(log_messages[-10:]))
                progress_bar.progress(processed_count / total_students)
                
    status_text.empty()
    progress_bar.empty()
    
    if updated_count > 0:
        save_dat_table()
        if 'dat_table_editor' in st.session_state:
            del st.session_state['dat_table_editor']
            
    # Hiển thị báo cáo chi tiết
    if failed_details:
        with st.expander(f"⚠️ Chi tiết {len(failed_details)} học viên không cập nhật được", expanded=only_missing == False):
            st.write("Nguyên nhân thất bại:")
            for item in failed_details[:50]:
                st.write(f"- **{item['name']}** ({item['cccd']}): {item['error']}")
            if len(failed_details) > 50:
                st.write(f"... và {len(failed_details) - 50} học viên khác.")
            st.info("💡 Mẹo: Nếu báo 'Không tìm thấy', hãy kiểm tra CCCD hoặc Tên có đúng với trên website không.")
            
    return updated_count, skipped_count

def sync_sheet1_to_sheet2():
    """Đồng bộ dữ liệu từ Sheet 1 sang Sheet 2 (DAT) - Tối ưu matching theo CCCD"""
    if not st.session_state.student_table:
        if st.session_state.dat_table:
            st.session_state.dat_table = []
            save_dat_table()
            st.rerun()
        return

    if 'dat_deleted_keys' not in st.session_state:
        st.session_state.dat_deleted_keys = set()

    # 1. Tạo lookup từ Sheet 1 để kiểm tra nhanh
    s1_cccd_map = {}
    s1_name_khoa_map = {}
    
    for s in st.session_state.student_table:
        cccd = normalize_cccd(s.get('CCCD', ''))
        name = normalize_name(s.get('Họ và tên', ''))
        khoa = str(s.get('Khoá', '')).strip()
        
        if cccd:
            s1_cccd_map[cccd] = s
        if name and khoa:
            s1_name_khoa_map[f"{name}_{khoa}"] = s

    # 2. Xóa các dòng trong Sheet 2 không còn tồn tại trong Sheet 1
    # Dựa trên logic: if (CCCD matches) OR (Name+Khoa matches)
    final_dat_table = []
    changed = False
    
    for row in st.session_state.dat_table:
        cccd = normalize_cccd(row.get('CCCD', ''))
        name = normalize_name(row.get('Họ và tên', ''))
        khoa = str(row.get('Khóa', '')).strip()
        
        # Kiểm tra xem có trong Sheet 1 không
        exists_in_s1 = False
        if cccd and cccd in s1_cccd_map:
            exists_in_s1 = True
        elif name and khoa and f"{name}_{khoa}" in s1_name_khoa_map:
            exists_in_s1 = True
            
        if exists_in_s1:
            final_dat_table.append(row)
        else:
            changed = True

    # 3. Thêm học viên mới từ Sheet 1
    # Tạo lookup hiện tại của Sheet 2
    dat_cccd_set = {normalize_cccd(r.get('CCCD', '')) for r in final_dat_table if normalize_cccd(r.get('CCCD', ''))}
    dat_name_khoa_set = {f"{normalize_name(r.get('Họ và tên', ''))}_{str(r.get('Khóa', '')).strip()}" for r in final_dat_table}

    for s in st.session_state.student_table:
        cccd = normalize_cccd(s.get('CCCD', ''))
        name = normalize_name(s.get('Họ và tên', ''))
        khoa = str(s.get('Khoá', '')).strip()
        
        if not name and not cccd: continue
        
        # Nếu đã bị xóa thủ công thì bỏ qua
        key = f"{name}_{khoa}"
        if key in st.session_state.dat_deleted_keys: continue

        # Kiểm tra xem đã có trong Sheet 2 chưa
        is_in_dat = False
        if cccd and cccd in dat_cccd_set:
            is_in_dat = True
        elif name and khoa and f"{name}_{khoa}" in dat_name_khoa_set:
            is_in_dat = True
            
        if not is_in_dat:
            new_row = {
                'STT': len(final_dat_table) + 1,
                'Họ và tên': s.get('Họ và tên', ''),
                'Mã học viên': '',
                'CCCD': s.get('CCCD', ''),
                'Ngày sinh': s.get('Ngày sinh', ''),
                'Mã khoá': '',
                'Khóa': khoa,
                'Tổng km': '',
                'Tổng giờ': '',
                'Đêm': '',
                'Trạng thái': 'Không đạt'
            }
            final_dat_table.append(new_row)
            if cccd: dat_cccd_set.add(cccd)
            if name and khoa: dat_name_khoa_set.add(f"{name}_{khoa}")
            changed = True

    # Sắp xếp lại STT
    for i, row in enumerate(final_dat_table):
        row['STT'] = i + 1
        
    if changed:
        st.session_state.dat_table = final_dat_table
        save_dat_table()
        st.info("🔄 Phát hiện thay đổi học viên, đang tự động kiểm DAT lại tất cả...")
        updated, skipped = run_full_dat_lookup()
        if updated > 0:
            st.success(f"✅ Đã tự động cập nhật DAT cho {updated} học viên.")
        st.rerun()

# Apply styles and initialize
setup_page_config()
apply_custom_styles()
init_session_state()
show_header()
with st.sidebar:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem; box-shadow: 0 2px 4px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
        <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">📁 Quản lý File</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # --- PHẦN KHÔI PHỤC: QUẢN LÝ FILE XLS ---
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
                                
                                # Tự động tổng hợp dữ liệu ngay sau khi upload
                                st.session_state.combined_df = combine_dataframes(
                                    st.session_state.dataframes, 
                                    existing_df=st.session_state.combined_df
                                )
                                if st.session_state.combined_df is not None:
                                    save_combined_df(st.session_state.combined_df)
                                    
                                # Tự động đồng bộ lên Cloud nếu được bật
                                check_and_auto_sync()
                                
                                st.success(f"✅ Đã tải và đồng bộ hệ thống: {uploaded_file.name}")
                                st.rerun()
                    except Exception as e:
                        st.error(f"Lỗi khi tải file {uploaded_file.name}: {e}")

    # Hiển thị danh sách file đã tải
    if st.session_state.dataframes:
        with st.expander("📋 Danh sách file đã tải", expanded=True):
            for fn in list(st.session_state.dataframes.keys()):
                col_f1, col_f2 = st.columns([4, 1])
                with col_f1:
                    st.caption(f"📎 {fn}")
                with col_f2:
                    if st.button("🗑️", key=f"del_{fn}", help=f"Xóa file {fn}"):
                        if delete_saved_file(fn):
                            del st.session_state.dataframes[fn]
                            
                            # Tự động tổng hợp lại dữ liệu sau khi xóa
                            if st.session_state.dataframes:
                                st.session_state.combined_df = combine_dataframes(st.session_state.dataframes, existing_df=None)
                                if st.session_state.combined_df is not None:
                                    save_combined_df(st.session_state.combined_df)
                            else:
                                st.session_state.combined_df = None
                            
                            # Tự động đồng bộ lên Cloud nếu được bật
                            check_and_auto_sync()
                            
                            st.rerun()
    st.markdown("---")
    
    # Nhập OpenAI API Key & Đồng bộ
    with st.expander("⚙️ Cấu hình & Đồng bộ", expanded=False):
        st.markdown("### 🔑 OpenAI API Key")
        api_key_input = st.text_input(
            "Nhập OpenAI API Key",
            value=st.session_state.get("openai_api_key", ""),
            type="password",
            help="Nhập API key để sử dụng OpenAI cho việc đối chiếu chính xác các cột dữ liệu",
            key="openai_api_key_input"
        )
        if api_key_input:
            st.session_state["openai_api_key"] = api_key_input
            st.success("✅ API Key đã được lưu!")
        elif st.session_state.get("openai_api_key"):
            pass
        else:
            st.session_state["openai_api_key"] = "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"
        
        st.markdown("---")
        st.markdown("### 🔄 Đồng bộ Dữ liệu")
        sync_enabled = st.checkbox(
            "Bật đồng bộ tự động",
            value=st.session_state.sync_config['sync_enabled'],
            help="Tự động đồng bộ dữ liệu lên Cloud mỗi 10 phút"
        )
        st.session_state.sync_config['sync_enabled'] = sync_enabled
        
        if sync_enabled:
            st.info("🔄 Đồng bộ tự động: Mỗi 10 phút")
            last_sync_time = st.session_state.sync_config.get('last_auto_sync_time')
            if last_sync_time:
                current_time = time.time()
                elapsed = current_time - last_sync_time
                sync_interval = st.session_state.sync_config.get('auto_sync_interval', 600)
                remaining = sync_interval - elapsed
                if remaining > 0:
                    minutes = int(remaining // 60)
                    seconds = int(remaining % 60)
                    st.caption(f"⏱️ Đồng bộ tiếp theo sau: {minutes} phút {seconds} giây")
                else:
                    st.caption("🔄 Đang đồng bộ...")
        
        remote_url = st.text_input(
            "URL máy chủ remote:",
            value=st.session_state.sync_config['remote_url'],
            help="URL của ứng dụng Streamlit Cloud"
        )
        st.session_state.sync_config['remote_url'] = remote_url
        
        local_url = st.text_input(
            "URL máy chủ local:",
            value=st.session_state.sync_config['local_url'],
            help="URL của máy chủ local"
        )
        st.session_state.sync_config['local_url'] = local_url
        
        sync_interval_minutes = st.number_input(
            "Khoảng thời gian đồng bộ (phút):",
            min_value=1,
            max_value=60,
            value=int(st.session_state.sync_config.get('auto_sync_interval', 600) // 60),
            help="Tự động đồng bộ sau mỗi X phút"
        )
        st.session_state.sync_config['auto_sync_interval'] = sync_interval_minutes * 60
        
        if st.session_state.sync_config['sync_enabled']:
            col_sync1, col_sync2 = st.columns(2)
            with col_sync1:
                if st.button("🔄 Đồng bộ lên Cloud", type="primary", use_container_width=True):
                    with st.spinner("Đang đồng bộ..."):
                        save_student_table()
                        sync_info = {
                            'timestamp': datetime.now().isoformat(),
                            'student_table_count': len(st.session_state.student_table),
                            'files_count': len(st.session_state.dataframes),
                            'has_combined': st.session_state.combined_df is not None
                        }
                        sync_info_file = os.path.join(BACKUP_DIR, "sync_info.json")
                        with open(sync_info_file, 'w', encoding='utf-8') as f:
                            json.dump(sync_info, f, ensure_ascii=False, indent=2)
                        st.success("✅ Đã đồng bộ!")
                        st.session_state.sync_config['last_sync'] = datetime.now().isoformat()
                        load_student_table.clear()
            
            with col_sync2:
                if st.button("⬇️ Đồng bộ từ Cloud", type="secondary", use_container_width=True):
                    with st.spinner("Đang tải dữ liệu..."):
                        sync_info_file = os.path.join(BACKUP_DIR, "sync_info.json")
                        if os.path.exists(sync_info_file):
                            saved_table = load_student_table()
                            if saved_table:
                                st.session_state.student_table = saved_table
                                st.success("✅ Đã tải dữ liệu!")
                                st.rerun()
                            else:
                                st.warning("Không tìm thấy dữ liệu")
                        else:
                            st.warning("Chưa có file đồng bộ")
            
            if st.session_state.sync_config.get('last_sync'):
                last_sync_str = st.session_state.sync_config['last_sync']
                try:
                    last_sync_dt = datetime.fromisoformat(last_sync_str)
                    time_ago = datetime.now() - last_sync_dt
                    minutes_ago = int(time_ago.total_seconds() // 60)
                    st.caption(f"✅ Lần đồng bộ cuối: {minutes_ago} phút trước")
                except:
                    st.caption(f"✅ Lần đồng bộ cuối: {last_sync_str}")
            
            if sync_enabled:
                check_and_auto_sync()

    # Liên kết đến trang Tra cứu DAT - PORT RIÊNG BIỆT
    st.markdown("---")
    st.markdown("""
    <div style="background: linear-gradient(135deg, #059669 0%, #10b981 100%); 
                padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 0.75rem;
                box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                border: 1px solid rgba(16, 185, 129, 0.3);">
        <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">📋 Tra cứu DAT</h3>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<p style='font-size: 0.85rem; color: #94a3b8; margin-bottom: 0.5rem;'>Trang tra cứu DAT chạy riêng biệt với đăng nhập bảo mật</p>", unsafe_allow_html=True)
    
    st.markdown("""
    <style>
    .dat-link-box {
        display: block;
        padding: 0.75rem 1rem;
        background: linear-gradient(135deg, #10b981 0%, #059669 100%);
        border-radius: 8px;
        color: #ffffff !important;
        text-decoration: none;
        font-size: 0.9rem;
        font-weight: 600;
        text-align: center;
        margin-bottom: 0.5rem;
        transition: all 0.2s ease;
        border: 1px solid rgba(16, 185, 129, 0.5);
    }
    .dat-link-box:hover {
        background: linear-gradient(135deg, #34d399 0%, #10b981 100%);
        box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);
    }
    .dat-link-secondary {
        display: block;
        padding: 0.5rem 0.75rem;
        background: rgba(16, 185, 129, 0.1);
        border: 1px solid rgba(16, 185, 129, 0.3);
        border-radius: 6px;
        color: #34d399 !important;
        text-decoration: none;
        font-size: 0.8rem;
        text-align: center;
    }
    </style>
    <a href="http://localhost:8502" target="_blank" class="dat-link-box">
        🔐 Mở Tra cứu DAT
    </a>
    <div style="text-align: center; margin-top: 0.5rem; color: #64748b; font-size: 0.75rem;">
        ➡️ http://localhost:8502
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("<p style='color: #64748b; font-size: 0.75rem; margin-top: 0.75rem; border-top: 1px solid rgba(71, 85, 105, 0.5); padding-top: 0.5rem;'><b>Tài khoản mặc định:</b><br/>admin / admin123<br/>dat_user / dat2024<br/>tra_cuu / dat123</p>", unsafe_allow_html=True)

# Main content
tab0, tab1, tab2 = st.tabs(["Bảng Thông tin", "Tổng hợp", "Báo cáo"])

# Tab 0: Bảng Thông tin
with tab0:
    # Tạo sub-tabs cho Sheet 1 (Thông tin Học viên) và Sheet 2 (DAT)
    sheet1_tab, sheet2_tab = st.tabs(["Thông tin Học viên (Sheet 1)", "DAT (Sheet 2)"])
    
    # Sheet 1: Thông tin Học viên
    with sheet1_tab:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
            <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700; text-shadow: 1px 1px 3px rgba(0,0,0,0.3);">👥 Thông tin Học viên</h2>
        </div>
        """, unsafe_allow_html=True)
        
        if st.session_state.combined_df is not None:
            st.info("Nhập tên và tên file Excel để tự động điền thông tin. Đảm bảo đã tổng hợp dữ liệu ở tab 'Tổng hợp' trước.")
            
            # Tạo cột mapping
            col_mapping = map_column_names(st.session_state.combined_df)
        
        # Tự động load lại dữ liệu từ backup nếu session_state trống
        if len(st.session_state.student_table) == 0:
            saved_table = load_student_table()
            if saved_table and len(saved_table) > 0:
                st.session_state.student_table = saved_table
            else:
                # Khởi tạo bảng trống nếu không có backup
                st.session_state.student_table = [{
                    'STT': 1,
                    'Họ và tên': '',
                    'Khoá': '',
                    'Ngày sinh': '',
                    'CCCD': '',
                    'Địa chỉ': '',
                    'Thầy': ''
                }]
        
        # Hiển thị thông báo thành công (nếu có) từ lần thêm trước
        if 'success_message' in st.session_state and st.session_state['success_message']:
            st.success(st.session_state['success_message'])
            # Xóa thông báo sau khi hiển thị để không hiển thị lại
            del st.session_state['success_message']
        
        # Hiển thị thông báo lỗi khóa (nếu có) - đặt trước form để dễ thấy
        # Sử dụng st.error() và st.info() để đảm bảo thông báo luôn hiển thị
        if 'khoa_error_message' in st.session_state:
            error_msg = st.session_state.get('khoa_error_message', '')
            # Kiểm tra và hiển thị thông báo lỗi
            if error_msg:
                error_msg_str = str(error_msg).strip()
                if error_msg_str and error_msg_str != 'None' and error_msg_str != '':
                    # Hiển thị thông báo lỗi với st.error() để đảm bảo luôn hiển thị
                    st.error(error_msg_str)
                    
                    # Hiển thị thông báo hướng dẫn nếu có
                    if 'khoa_info_message' in st.session_state:
                        info_msg = st.session_state.get('khoa_info_message', '')
                        if info_msg:
                            info_msg_str = str(info_msg).strip()
                            if info_msg_str and info_msg_str != 'None' and info_msg_str != '':
                                st.info(info_msg_str)
        
        def process_student_insertion(found_info, input_name, input_file, input_thay, mapping):
            ngay_sinh = get_value_from_row(found_info, 'ngay_sinh')
            cccd = get_value_from_row(found_info, 'cccd')
            dia_chi = get_value_from_row(found_info, 'dia_chi')
            thay = get_value_from_row(found_info, 'thầy')
            
            if input_thay and input_thay.strip():
                thay = input_thay.strip()
            
            display_name = input_name if input_name else ''
            if not display_name and 'ngày sinh' in mapping:
                name_cols = [col for col in found_info.index if any(kw in str(col).lower() for kw in ['tên', 'name', 'họ'])]
                if name_cols:
                    display_name = str(found_info[name_cols[0]]) if pd.notna(found_info[name_cols[0]]) else ''
            
            khoa = input_file.strip() if input_file else ''
            if khoa:
                khoa = khoa[0].upper() + khoa[1:] if len(khoa) > 1 else khoa.upper()
            
            display_name = capitalize_words(display_name if display_name else input_name)
            dia_chi = capitalize_words(dia_chi)
            thay = capitalize_words(thay)
            
            dup_type, dup_info = check_duplicate_student(
                st.session_state.student_table, 
                display_name, 
                khoa, 
                ngay_sinh
            )
            
            if dup_type == 'exact':
                error_msg = f"⚠️ Trùng dữ liệu! Học viên '{display_name}' (Khóa: {khoa}, Ngày sinh: {ngay_sinh}) đã tồn tại ở dòng STT {dup_info['index']}."
                st.error(error_msg)
                st.session_state['focus_name_input'] = True
            elif dup_type == 'different_dob':
                error_msg = f"⚠️ Trùng dữ liệu! Học viên '{display_name}' (Khóa: {khoa}) đã tồn tại ở dòng STT {dup_info['index']} với ngày sinh: {dup_info['ngay_sinh']}. Ngày sinh hiện tại: {ngay_sinh if ngay_sinh else '(trống)'}."
                st.error(error_msg)
                st.session_state['focus_name_input'] = True
            else:
                new_stt = len(st.session_state.student_table) + 1
                st.session_state.student_table.append({
                    'STT': new_stt,
                    'Họ và tên': display_name,
                    'Khoá': khoa,
                    'Ngày sinh': ngay_sinh,
                    'CCCD': cccd,
                    'Địa chỉ': dia_chi,
                    'Thầy': thay
                })
                save_student_table()
                check_and_auto_sync()
                
                missing_fields = []
                if not ngay_sinh or ngay_sinh.strip() == '': missing_fields.append("Ngày sinh")
                if not cccd or cccd.strip() == '': missing_fields.append("CCCD")
                if not dia_chi or dia_chi.strip() == '': missing_fields.append("Địa chỉ")
                
                if not missing_fields:
                    st.success("✅ Thêm hv thành công!")
                else:
                    missing_text = ", ".join(missing_fields)
                    st.success(f"✅ Thêm hv thành công. Thiếu: {missing_text}")
                
                st.session_state['focus_name_input'] = True

        # Form để thêm/sửa dòng
        st.markdown("### Nhập thông tin")
        
        # Form để thêm/sửa dòng
        with st.form("form_tim_them", clear_on_submit=True):
            
            col_form1, col_form2, col_form3 = st.columns([1, 1, 1], gap="small")
            
            with col_form1:
                new_name = st.text_input("Họ và tên:", key="new_name_form", placeholder="Ví dụ: Nguyễn Văn A")
                # Hiển thị lỗi trùng dữ liệu (nếu có)
                if 'duplicate_error' in st.session_state:
                    st.markdown(f"<div style='color: #dc3545; font-size: 0.9em; margin-top: -1rem; margin-bottom: 0.5rem;'>{st.session_state.duplicate_error}</div>", unsafe_allow_html=True)
                    del st.session_state.duplicate_error
            with col_form2:
                new_file = st.text_input("Khóa:", key="new_file_form", placeholder="Ví dụ: Bk16, B01K14", help="Nhập khóa (có thể có khoảng trắng hoặc viết hoa/thường). Bấm Enter để tự động tìm và thêm.")
            with col_form3:
                new_thay = st.text_input("Thầy:", key="new_thay_form", placeholder="Ví dụ: Thầy Nguyễn Văn B", help="Nhập thông tin thầy. Bấm Enter để tự động tìm và thêm.")
            
            # Nút submit (sẽ được trigger khi bấm Enter)
            submitted = st.form_submit_button("Tìm và Thêm (hoặc bấm Enter)", type="primary")
        
        # Xử lý khi form được submit (bấm Enter hoặc bấm nút)
        if submitted:
            # Luôn đánh dấu để focus vào ô Họ và tên sau khi rerun (dù thành công hay thất bại)
            st.session_state['focus_name_input'] = True
            
            # Kiểm tra điều kiện: phải có cả tên và khóa
            if not new_name or not new_name.strip():
                st.warning("⚠️ Vui lòng nhập họ và tên!")
                st.session_state['focus_name_input'] = True
            elif not new_file or not new_file.strip():
                st.warning("⚠️ Vui lòng nhập khóa!")
                st.session_state['focus_name_input'] = True
            else:
                # Có cả tên và khóa, tiến hành tìm kiếm
                # Kiểm tra khóa có tồn tại không trước
                # Kiểm tra nếu combined_df không có hoặc rỗng
                if st.session_state.combined_df is None or st.session_state.combined_df.empty:
                    error_msg = f"⚠️ Chưa có dữ liệu trong hệ thống! Không tìm thấy thông tin khóa '{new_file.strip()}' - khóa chưa được add vào hệ thống!"
                    info_msg = "💡 Vui lòng upload file Excel chứa khóa này trước khi thêm học viên."
                    st.error(error_msg)
                    st.info(info_msg)
                    st.session_state['focus_name_input'] = True
                else:
                    khoa_exists = check_khoa_exists(st.session_state.combined_df, new_file.strip())
                    
                    if not khoa_exists:
                        error_msg = f"⚠️ Không tìm thấy thông tin khóa '{new_file.strip()}' - khóa chưa được add vào hệ thống!"
                        info_msg = "💡 Vui lòng upload file Excel chứa khóa này trước khi thêm học viên."
                        st.error(error_msg)
                        st.info(info_msg)
                        st.session_state['focus_name_input'] = True
                    else:
                        # Khóa tồn tại - không xóa thông báo ở đây, để thông báo tự động biến mất khi submit thành công
                        # Chỉ xóa thông báo khi thực sự thêm thành công học viên
                        pass
                        
                        # Khóa tồn tại, tìm kiếm học viên
                        from ai_utils import find_all_student_info_by_file
                        found_infos = find_all_student_info_by_file(st.session_state.combined_df, new_name.strip(), new_file.strip())
                        
                        if found_infos and len(found_infos) > 0:
                            if len(found_infos) == 1:
                                process_student_insertion(found_infos[0], new_name.strip(), new_file.strip(), new_thay.strip() if new_thay else '', col_mapping)
                            else:
                                st.session_state.pending_duplicates = [row.to_dict() for row in found_infos]
                                st.session_state.pending_duplicate_params = {
                                    'name': new_name.strip(),
                                    'khoa': new_file.strip(),
                                    'thay': new_thay.strip() if new_thay else ''
                                }
                                st.session_state['focus_name_input'] = False
                        else:
                            # Khóa tồn tại nhưng không tìm thấy tên học viên
                            warning_msg = f"⚠️ Tên học viên không tìm thấy trong khóa {new_file.strip()} vui lòng kiểm tra lại"
                            st.warning(warning_msg)
                            st.session_state['focus_name_input'] = True
        
        # Yêu cầu chọn học viên nếu trùng tên
        if 'pending_duplicates' in st.session_state and st.session_state.pending_duplicates:
            st.warning(f"⚠️ Phát hiện {len(st.session_state.pending_duplicates)} học viên trùng tên '{st.session_state.pending_duplicate_params['name']}' trong khóa {st.session_state.pending_duplicate_params['khoa']}! Vui lòng chọn đúng học viên ở bảng dưới:")
            
            df_display = pd.DataFrame(st.session_state.pending_duplicates)
            df_display = df_display.dropna(axis=1, how='all')
            
            if 'Chọn' not in df_display.columns:
                df_display.insert(0, 'Chọn', False)
                
            edited_dup_df = st.data_editor(
                df_display,
                hide_index=True,
                column_config={
                    "Chọn": st.column_config.CheckboxColumn(
                        "Chọn",
                        help="Chọn học viên đúng",
                        default=False,
                    )
                },
                disabled=df_display.columns.drop("Chọn").tolist(),
                key="duplicate_selector",
                use_container_width=True
            )
            
            selected_rows = edited_dup_df[edited_dup_df['Chọn'] == True]
            if not selected_rows.empty:
                selected_idx = selected_rows.index[0]
                selected_row = pd.Series(st.session_state.pending_duplicates[selected_idx])
                
                params = st.session_state.pending_duplicate_params
                process_student_insertion(selected_row, params['name'], params['khoa'], params['thay'], col_mapping)
                
                del st.session_state.pending_duplicates
                del st.session_state.pending_duplicate_params
                st.rerun()

        # Các nút khác
        col_btn2, col_btn3, col_btn4 = st.columns(3)
        with col_btn2:
            if st.button("Thêm Dòng Trống"):
                new_stt = len(st.session_state.student_table) + 1
                st.session_state.student_table.append({
                    'STT': new_stt,
                    'Họ và tên': '',
                    'Khoá': '',
                    'Ngày sinh': '',
                    'CCCD': '',
                    'Địa chỉ': '',
                    'Thầy': ''
                })
                # Tự động sao lưu
                save_student_table()
                st.session_state['focus_name_input'] = True
                st.rerun()
        
        with col_btn3:
            if st.button("Xóa Tất cả"):
                st.session_state.student_table = []
                # Tự động sao lưu
                save_student_table()
                st.session_state['focus_name_input'] = True
                st.rerun()
        
        with col_btn4:
            if st.button("🔄 Khôi phục dữ liệu", help="Khôi phục dữ liệu từ file backup"):
                with st.spinner("Đang khôi phục dữ liệu..."):
                    # Load lại từ file backup
                    saved_table = load_student_table()
                    if saved_table:
                        st.session_state.student_table = saved_table
                        # Load lại dữ liệu tổng hợp
                        saved_combined = load_latest_combined_df()
                        if saved_combined is not None:
                            st.session_state.combined_df = saved_combined
                        st.session_state['focus_name_input'] = True
                        st.success(f"✅ Đã khôi phục {len(saved_table)} dòng dữ liệu từ backup!")
                        st.rerun()
                    else:
                        st.warning("⚠️ Không tìm thấy file backup để khôi phục!")

        # JavaScript tối ưu hoàn hảo để focus vào ô Họ và tên - Đặt ở cuối khu vực để tăng độ ưu tiên
        if st.session_state.get('focus_name_input', False):
            st.markdown("""
<script>
(function(){
    function exhaustiveFocus() {
        // Tìm toàn bộ input text trong trang
        var inputs = document.querySelectorAll('input[type="text"]');
        var targetInput = null;
        
        for (var i = 0; i < inputs.length; i++) {
            var input = inputs[i];
            
            // BỎ QUA các input nằm trong data editor (bảng dữ liệu)
            if (input.closest('[data-testid="stDataEditor"]')) continue;
            
            // 1. Kiểm tra aria-label chính xác (Ưu tiên nhất)
            var ariaLabel = (input.getAttribute('aria-label') || '').toLowerCase();
            if (ariaLabel === 'họ và tên:' || ariaLabel === 'họ và tên') {
                targetInput = input;
                break;
            }
            
            // 2. Kiểm tra label đi kèm
            var container = input.closest('[data-testid="stTextInput"]');
            if (container) {
                var label = container.querySelector('label');
                if (label) {
                    var txt = (label.textContent || '').trim().toLowerCase();
                    if (txt === 'họ và tên:' || txt === 'họ và tên') {
                        targetInput = input;
                        break;
                    }
                }
            }

            // 3. Kiểm tra placeholder làm phương án dự phòng cuối cùng
            var placeholder = (input.getAttribute('placeholder') || '').toLowerCase();
            if (placeholder.indexOf('nguyễn văn a') !== -1) {
                targetInput = input;
                break;
            }
        }
        
        if (targetInput && targetInput.focus) {
            // Đảm bảo phần tử hiển thị
            targetInput.scrollIntoView({behavior: 'instant', block: 'center'});
            targetInput.focus();
            if (targetInput.setSelectionRange) {
                targetInput.setSelectionRange(0, 0);
            }
            targetInput.value = '';
            // Thông báo cho Streamlit
            targetInput.dispatchEvent(new Event('input', { bubbles: true }));
            return true;
        }
        return false;
    }
    
    // Thử focus nhanh và dồn dập
    [50, 200, 450, 800, 1200].forEach(function(d) {
        setTimeout(exhaustiveFocus, d);
    });
})();
</script>
""", unsafe_allow_html=True)
            st.session_state['focus_name_input'] = False
        
        # Tách bảng ra ngoài columns để có thể full width
        st.markdown("---")
        
        # Hiển thị bảng - full width
        if st.session_state.student_table and len(st.session_state.student_table) > 0:
            st.markdown("### Thông tin Học viên")
            
            # Cập nhật STT
            for i, row in enumerate(st.session_state.student_table):
                row['STT'] = i + 1
            
            # Chuyển đổi sang DataFrame để hiển thị
            df_display = pd.DataFrame(st.session_state.student_table)
            
            # Loại bỏ cột not_found khỏi hiển thị (nếu có)
            display_cols = [col for col in df_display.columns if col != 'not_found']
            df_to_show = df_display[display_cols].copy()
            
            # Thêm cột "🗑️" với checkbox vào đầu dataframe (trước STT)
            # Sử dụng một cột ẩn để lưu trạng thái checkbox
            if '🗑️' not in df_to_show.columns:
                df_to_show.insert(0, '🗑️', False)
            
            # Cấu hình cột cho data_editor - tự động điều chỉnh theo nội dung
            column_config = {}
            for col in df_to_show.columns:
                if col == '🗑️':
                    column_config[col] = st.column_config.CheckboxColumn(
                        col,
                        help="Click để xóa dòng này",
                        default=False,
                        width="small"
                    )
                elif col == 'Thầy':
                    column_config[col] = st.column_config.TextColumn(
                        col,
                        help="Có thể chỉnh sửa thông tin. Bấm Enter để nhảy xuống ô phía dưới.",
                        default="",
                        width="medium"  # Medium để tự động điều chỉnh
                    )
                elif col == 'STT':
                    column_config[col] = st.column_config.NumberColumn(
                        col,
                        disabled=True,
                        width="small"
                    )
                else:
                    # Các cột khác tự động điều chỉnh theo nội dung
                    column_config[col] = st.column_config.TextColumn(
                        col,
                        disabled=True,
                        width="medium"  # Medium để tự động điều chỉnh theo nội dung
                    )
            
            # Hiển thị với data_editor để cho phép chỉnh sửa cột Thầy và chọn xóa - full màn hình
            edited_df = st.data_editor(
                df_to_show,
                column_config=column_config,
                use_container_width=True,
                height='stretch',  # Kéo dãn full màn hình
                key="student_table_editor"
            )
            
            # JavaScript tối ưu để xử lý Enter trong cột "Thầy"
            st.markdown("""
<script>
(function(){
function s(){var e=document.querySelector('[data-testid="stDataEditor"]');if(!e)return!1;
var h=e.querySelectorAll('th'),ti=-1;for(var i=0;i<h.length;i++)if((h[i].textContent||h[i].innerText||'').trim()==='Thầy'){ti=i;break}
if(ti===-1)return!1;var r=e.querySelectorAll('tbody tr'),inp=[];
for(var i=0;i<r.length;i++){var c=r[i].querySelectorAll('td');if(c.length>ti){var in=c[ti].querySelector('input[type="text"]');if(in)inp.push(in)}}
for(var i=0;i<inp.length;i++){(function(in,n){var ni=in.cloneNode(true);in.parentNode.replaceChild(ni,in);
ni.addEventListener('keydown',function(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();e.stopPropagation();
var nx=n<inp.length?inp[n]:inp[0];if(nx){nx.removeAttribute('readonly');nx.removeAttribute('disabled');
nx.scrollIntoView({behavior:'smooth',block:'center'});setTimeout(function(){nx.click();nx.focus();
nx.setSelectionRange&&nx.setSelectionRange(nx.value.length,nx.value.length)},50)}}});
inp[i]=ni})(inp[i],i+1)}return!0}
var a=[300,600,1000];for(var i=0;i<a.length;i++)setTimeout(s,a[i]);
if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',function(){setTimeout(s,500)});else setTimeout(s,300);
var o=new MutationObserver(function(){setTimeout(s,200)});o.observe(document.body,{childList:!0,subtree:!0});
})();
</script>
""", unsafe_allow_html=True)
            
            # Xử lý xóa các dòng khi người dùng check vào ô 🗑️
            if '🗑️' in edited_df.columns:
                rows_to_delete = []
                for idx, row in edited_df.iterrows():
                    # Nếu checkbox được check (True), thêm vào danh sách xóa
                    if pd.notna(row['🗑️']) and row['🗑️'] == True:
                        rows_to_delete.append(idx)
                
                if rows_to_delete:
                    # Xóa các dòng đã chọn (xóa từ cuối lên để không ảnh hưởng index)
                    for idx in sorted(rows_to_delete, reverse=True):
                        if idx < len(st.session_state.student_table):
                            st.session_state.student_table.pop(idx)
                    
                    # Tự động cập nhật STT cho các dòng còn lại
                    for i in range(len(st.session_state.student_table)):
                        st.session_state.student_table[i]['STT'] = i + 1
                    
                    save_student_table()
                    check_and_auto_sync()
                    st.session_state['focus_name_input'] = True
                    st.success(f"Đã xóa {len(rows_to_delete)} dòng!")
                    st.rerun()
            
            # Cập nhật lại session_state nếu có thay đổi (trừ cột 🗑️)
            df_without_delete = edited_df.drop(columns=['🗑️']) if '🗑️' in edited_df.columns else edited_df
            df_to_show_without_delete = df_to_show.drop(columns=['🗑️']) if '🗑️' in df_to_show.columns else df_to_show
            
            # So sánh dữ liệu cũ và mới để phát hiện thay đổi
            old_table_str = str([dict(row) for _, row in df_to_show_without_delete.iterrows()])
            new_table_str = str([dict(row) for _, row in df_without_delete.iterrows()])
            
            if old_table_str != new_table_str:
                # Cập nhật tất cả dữ liệu từ edited_df về session_state
                updated_table = []
                for idx, row in df_without_delete.iterrows():
                    row_dict = {}
                    for col in df_without_delete.columns:
                        if col != '🗑️':
                            value = row[col]
                            row_dict[col] = str(value).strip() if pd.notna(value) else ''
                    updated_table.append(row_dict)
                
                # Cập nhật session_state
                st.session_state.student_table = updated_table
                
                # Tự động lưu ngay lập tức và cập nhật Excel
                save_student_table()
            
            st.markdown("---")
            
            # Chức năng cập nhật lại thông tin
            st.markdown("#### Cập nhật lại thông tin")
            col_update1, col_update2 = st.columns([1, 1])
            with col_update1:
                st.info("Chức năng này sẽ tự động tìm lại thông tin từ Excel và cập nhật lại các trường: Ngày sinh, CCCD, Địa chỉ (dựa trên tên và khóa).")
            with col_update2:
                if st.button("Cập nhật lại tất cả", type="primary"):
                    updated_count = 0
                    not_found_count = 0
                    
                    with st.spinner("Đang cập nhật thông tin..."):
                        for idx, row in enumerate(st.session_state.student_table):
                            student_name = row.get('Họ và tên', '').strip()
                            student_khoa = row.get('Khoá', '').strip()
                            
                            if not student_name or not student_khoa:
                                continue
                            
                            # Tìm file Excel dựa trên khóa
                            # Khóa thường chứa tên file (ví dụ: "Bk16" trong "bao cao 1- Bk16.xlsx")
                            found_info = None
                            
                            # Thử tìm trong tất cả các file (chuẩn hóa để bỏ khoảng trắng, không phân biệt hoa thường)
                            normalized_khoa = normalize_file_name(student_khoa)
                            for file_name in st.session_state.dataframes.keys():
                                normalized_file = normalize_file_name(file_name)
                                if normalized_khoa in normalized_file or normalized_file in normalized_khoa:
                                    # Tìm thông tin học viên trong file này
                                    found_info = find_student_info_by_file(
                                        st.session_state.combined_df, 
                                        student_name, 
                                        file_name
                                    )
                                    if found_info is not None:
                                        break
                            
                            # Nếu không tìm thấy theo khóa, thử tìm trong tất cả file
                            if found_info is None:
                                for file_name in st.session_state.dataframes.keys():
                                    found_info = find_student_info_by_file(
                                        st.session_state.combined_df, 
                                        student_name, 
                                        file_name
                                    )
                                    if found_info is not None:
                                        break
                            
                            if found_info is not None:
                                # Cập nhật thông tin từ Excel
                                # Lấy thông tin từ mapping cho ngày sinh
                                if 'ngày sinh' in col_mapping:
                                    col_name = col_mapping['ngày sinh']
                                    if col_name in found_info.index:
                                        value = found_info[col_name]
                                        if pd.notna(value):
                                            new_ngay_sinh = str(value).strip()
                                            if new_ngay_sinh.lower() != 'nan':
                                                st.session_state.student_table[idx]['Ngày sinh'] = new_ngay_sinh
                                
                                # Lấy CCCD từ cột thứ 4 (sau khi loại trừ Nguồn_File, Sheet)
                                valid_cols = [col for col in found_info.index if col not in ['Nguồn_File', 'Sheet']]
                                if len(valid_cols) >= 4:
                                    col_cccd = valid_cols[3]  # Cột thứ 4 (index 3)
                                    if col_cccd in found_info.index:
                                        value = found_info[col_cccd]
                                        if pd.notna(value):
                                            new_cccd = str(value).strip()
                                            if new_cccd.lower() != 'nan':
                                                st.session_state.student_table[idx]['CCCD'] = new_cccd
                                
                                # Lấy Địa chỉ từ cột thứ 5 (sau khi loại trừ Nguồn_File, Sheet)
                                if len(valid_cols) >= 5:
                                    col_dia_chi = valid_cols[4]  # Cột thứ 5 (index 4)
                                    if col_dia_chi in found_info.index:
                                        value = found_info[col_dia_chi]
                                        if pd.notna(value):
                                            new_dia_chi = str(value).strip()
                                            if new_dia_chi.lower() != 'nan':
                                                new_dia_chi = capitalize_words(new_dia_chi)
                                                st.session_state.student_table[idx]['Địa chỉ'] = new_dia_chi
                                
                                updated_count += 1
                            else:
                                not_found_count += 1
                    
                    save_student_table()
                    check_and_auto_sync()
                    
                    if updated_count > 0:
                        st.success(f"Đã cập nhật {updated_count} học viên!")
                    if not_found_count > 0:
                        st.warning(f"Không tìm thấy thông tin cho {not_found_count} học viên.")
                    st.rerun()
            
            st.markdown("---")
            
            # Chức năng xóa từng dòng
            st.markdown("#### Xóa dòng")
            if len(st.session_state.student_table) > 0:
                delete_col1, delete_col2 = st.columns([1, 1])
                with delete_col1:
                    delete_index = st.number_input(
                        "Nhập STT của dòng cần xóa:",
                        min_value=1,
                        max_value=len(st.session_state.student_table),
                        value=1,
                        step=1,
                        key="delete_index"
                    )
                with delete_col2:
                    st.markdown("<br>", unsafe_allow_html=True)
                    if st.button("Xóa dòng này", type="secondary"):
                        if 1 <= delete_index <= len(st.session_state.student_table):
                            st.session_state.student_table.pop(delete_index - 1)
                            # Tự động sao lưu
                            save_student_table()
                            st.success(f"Đã xóa dòng {delete_index}!")
                            st.rerun()
            
            # Tùy chọn xuất
            st.markdown("---")
            st.markdown("### Xuất báo cáo")
            export_df = pd.DataFrame(st.session_state.student_table)
            
            col_exp1, col_exp2 = st.columns(2)
            
            with col_exp1:
                file_data_excel = export_to_excel(export_df, f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
                # Tự động sao lưu dữ liệu xuất
                save_exported_data(export_df, 'excel')
                st.download_button(
                    label="Tải file Excel (.xlsx)",
                    data=file_data_excel,
                    file_name=f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
            
            with col_exp2:
                file_data_csv = export_to_csv(export_df)
                # Tự động sao lưu dữ liệu xuất
                save_exported_data(export_df, 'csv')
                st.download_button(
                    label="Tải file CSV (.csv)",
                    data=file_data_csv,
                    file_name=f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv"
                )
        else:
            st.info("Bảng trống. Hãy thêm dòng mới để bắt đầu!")
        
        if st.session_state.combined_df is None:
            if st.session_state.dataframes:
                st.warning("Vui lòng tổng hợp dữ liệu ở tab 'Tổng hợp' trước khi sử dụng chức năng này!")
            else:
                st.info("Vui lòng tải lên các file Excel ở sidebar và tổng hợp dữ liệu trước!")
    
    # Sheet 2: DAT - Viết lại từ đầu
    with sheet2_tab:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05); border: 1px solid rgba(71, 85, 105, 0.5);">
            <h2 style="color: #e2e8f0; margin: 0; font-size: 1.5rem; font-weight: 700; text-shadow: 1px 1px 3px rgba(0,0,0,0.5);">📋 DAT (Sheet 2)</h2>
        </div>
        """, unsafe_allow_html=True)

        # 1. Khởi tạo dat_table - load từ file hoặc tạo từ Sheet 1
        # DI CHUYỂN LÊN ĐẦU: Đảm bảo dữ liệu luôn mới nhất trước khi làm bất cứ việc gì khác
        if not st.session_state.dat_table or len(st.session_state.dat_table) == 0:
            # Thử load từ file trước
            loaded_dat_table = load_dat_table()
            if loaded_dat_table and len(loaded_dat_table) > 0:
                st.session_state.dat_table = loaded_dat_table
            else:
                # Tự động tạo bảng DAT từ Sheet 1 - Đảm bảo lấy TẤT CẢ học viên
                if st.session_state.student_table and len(st.session_state.student_table) > 0:
                    st.session_state.dat_table = []
                    existing_keys = set()
                    existing_cccds = set()
                    
                    for student in st.session_state.student_table:
                        if isinstance(student, dict):
                            name = str(student.get('Họ và tên', '')).strip()
                            khoa = str(student.get('Khoá', '')).strip()
                            cccd = normalize_cccd(str(student.get('CCCD', '')).strip())
                            
                            # Tạo key để kiểm tra trùng lặp
                            if name and khoa:
                                normalized_name = normalize_name(name)
                                key = f"{normalized_name}_{khoa}"
                            elif cccd:
                                key = f"cccd_{cccd}"
                            else:
                                # Nếu không có tên, khoá, hoặc CCCD, vẫn thêm nhưng dùng STT làm key
                                key = f"row_{len(st.session_state.dat_table) + 1}"
                            
                            # Kiểm tra trùng lặp theo key hoặc CCCD
                            is_duplicate = False
                            if key in existing_keys:
                                is_duplicate = True
                            elif cccd and cccd in existing_cccds:
                                is_duplicate = True
                            
                            # Chỉ thêm nếu chưa có (tránh trùng lặp ngay từ đầu)
                            if not is_duplicate:
                                # Auto fetch background data when added from Sheet 1
                                fetched_data, _ = fetch_dat_for_student_bg(cccd, name, khoa, str(student.get('Ngày sinh', '')).strip())
                                if fetched_data:
                                    dat_row = {
                                        'STT': len(st.session_state.dat_table) + 1,
                                        'Họ và tên': fetched_data['Họ và tên'],
                                        'Mã học viên': fetched_data['Mã học viên'],
                                        'CCCD': fetched_data['CCCD'],
                                        'Ngày sinh': fetched_data['Ngày sinh'],
                                        'Mã khoá': fetched_data['Mã khoá'] if fetched_data.get('Mã khoá') else '',
                                        'Khóa': fetched_data['Khóa'] if fetched_data.get('Khóa') and fetched_data.get('Khóa') != '.' else khoa if khoa else '',
                                        'Tổng km': fetched_data['Tổng km'],
                                        'Tổng giờ': fetched_data['Tổng giờ'],
                                        'Đêm': fetched_data['Đêm'],
                                        'Trạng thái': ''
                                    }
                                    dat_row['Trạng thái'] = check_trang_thai_dat(
                                        dat_row['Khóa'], dat_row['Tổng km'], dat_row['Tổng giờ'], dat_row['Đêm']
                                    )
                                else:
                                    dat_row = {
                                        'STT': len(st.session_state.dat_table) + 1,
                                        'Họ và tên': name if name else '',
                                        'Mã học viên': str(student.get('Mã học viên', '')).strip(),
                                        'CCCD': str(student.get('CCCD', '')).strip(),
                                        'Ngày sinh': str(student.get('Ngày sinh', '')).strip(),
                                        'Mã khoá': '',
                                        'Khóa': khoa if khoa else '',
                                        'Tổng km': '',
                                        'Tổng giờ': '',
                                        'Đêm': '',
                                        'Trạng thái': 'Không đạt'
                                    }
                                st.session_state.dat_table.append(dat_row)
                                existing_keys.add(key)
                                if cccd:
                                    existing_cccds.add(cccd)
                    save_dat_table()
        
        # Loại bỏ trùng lặp ngay lập tức
        st.session_state.dat_table = deduplicate_dat_table(st.session_state.dat_table)
        
        # Khởi tạo danh sách các key đã bị xóa thủ công (không tự động thêm lại)
        if 'dat_deleted_keys' not in st.session_state:
            # Load từ file nếu có
            try:
                from config_utils import DAT_DELETED_KEYS_FILE
                if os.path.exists(DAT_DELETED_KEYS_FILE):
                    with open(DAT_DELETED_KEYS_FILE, 'r', encoding='utf-8') as f:
                        deleted_keys_list = json.load(f)
                        st.session_state.dat_deleted_keys = set(deleted_keys_list)
                else:
                    st.session_state.dat_deleted_keys = set()
            except Exception as e:
                st.session_state.dat_deleted_keys = set()
        
        # Tự động đồng bộ từ Sheet 1: thêm học viên mới và xóa học viên đã bị xóa ở Sheet 1
        if st.session_state.student_table and len(st.session_state.student_table) > 0:
            sync_sheet1_to_sheet2()

        # Mới: Tích hợp Tra cứu DAT Website vào Sheet 2 (Giao diện hợp nhất)
        with st.expander("🌐 Tra cứu DAT Website", expanded=False):
            if not st.session_state.dat_logged_in:
                if st.button("Đăng nhập DAT Website"):
                    with st.spinner("Đang kết nối tới hệ thống DAT..."):
                        if 'dat_scraper' not in st.session_state:
                            st.session_state.dat_scraper = DatScraper()
                        scraper = st.session_state.dat_scraper
                        success, msg = scraper.login()
                        if success:
                            st.session_state.dat_logged_in = True
                            st.success("✅ Đã kết nối tới hệ thống DAT")
                            st.rerun()
                        else:
                            st.error(f"❌ Không thể kết nối tới hệ thống DAT: {msg}")
            else:
                st.info("💡 Đã kết nối hệ thống DAT. Bạn có thể tra cứu thông tin học viên tự động.")
                col_btn_auto1, col_btn_auto2 = st.columns(2)
                with col_btn_auto1:
                    if st.button("🚀 Tự động kiểm DAT (Nhanh)", type="primary", use_container_width=True, key="btn_auto_fast_v2"):
                        if not st.session_state.dat_table:
                            st.warning("Bảng DAT hiện đang trống.")
                        else:
                            updated, skipped = run_full_dat_lookup(only_missing=True)
                            if updated > 0:
                                st.success(f"✅ Cập nhật thành công {updated} học viên.")
                            st.rerun()

                with col_btn_auto2:
                    if st.button("🔄 Tự động kiểm DAT (Tất cả)", use_container_width=True, key="btn_auto_all_v2"):
                        if not st.session_state.dat_table:
                            st.warning("Bảng DAT hiện đang trống.")
                        else:
                            updated, skipped = run_full_dat_lookup(only_missing=False)
                            if updated > 0:
                                st.success(f"✅ Cập nhật lại {updated} học viên.")
                            st.rerun()

        
        # 3. Hiển thị bảng DAT
        st.markdown("---")
        st.markdown("### 📊 Bảng DAT")
        
        # Nút lấy dữ liệu tự động và xóa dòng đã chọn - đặt ngay dưới tiêu đề
        if st.session_state.dat_table and len(st.session_state.dat_table) > 0:
            col_cap, col_auto, col_del = st.columns([2, 1.5, 1.5])
            with col_cap:
                st.caption("💡 Chọn checkbox để xóa dòng, hoặc nhấn nút lấy dữ liệu tự động bên cạnh")
            with col_auto:
                if st.button("🚀 Lấy dữ liệu DAT", type="primary", use_container_width=True):
                    # Khởi tạo scraper nếu chưa có
                    if 'dat_scraper' not in st.session_state:
                        st.session_state.dat_scraper = DatScraper()
                        st.session_state.dat_logged_in = False
                        st.session_state.dat_courses = {"ALL": "Tất cả các khóa"}
                    
                    scraper = st.session_state.dat_scraper
                    
                    if not st.session_state.dat_logged_in:
                        with st.spinner("Đang kết nối tới hệ thống DAT..."):
                            success, msg = scraper.login()
                            if success:
                                st.session_state.dat_logged_in = True
                                st.session_state.dat_courses.update(scraper.get_courses())
                                st.success("✅ Đã kết nối tới hệ thống DAT")
                            else:
                                st.error(f"❌ Không thể kết nối tới hệ thống DAT: {msg}")
                    
                    if st.session_state.dat_logged_in:
                        updated, skipped = run_full_dat_lookup()
                        if updated > 0:
                            st.success(f"✅ Đã cập nhật dữ liệu DAT cho {updated} học viên!")
                        else:
                            st.warning("⚠️ Không tìm thấy dữ liệu DAT mới nào để cập nhật.")
                        time.sleep(2)
                        st.rerun()
            with col_del:
                if st.button("🗑️ Xóa dòng đã chọn", type="secondary", use_container_width=True):
                    # Kiểm tra các dòng đã chọn trong session_state
                    if 'dat_selected_rows' in st.session_state and st.session_state.dat_selected_rows:
                        rows_to_delete = sorted(st.session_state.dat_selected_rows, reverse=True)
                        deleted_count = 0
                        deleted_keys = set()
                        
                        # Lấy key của các dòng sẽ bị xóa để đánh dấu không tự động thêm lại
                        for idx in rows_to_delete:
                            if 0 <= idx < len(st.session_state.dat_table):
                                row = st.session_state.dat_table[idx]
                                if isinstance(row, dict):
                                    name = str(row.get('Họ và tên', '')).strip()
                                    khoa = str(row.get('Khóa', '')).strip()
                                    if name and khoa:
                                        normalized_name = normalize_name(name)
                                        key = f"{normalized_name}_{khoa}"
                                        deleted_keys.add(key)
                        
                        # Xóa các dòng đã chọn
                        for idx in rows_to_delete:
                            if 0 <= idx < len(st.session_state.dat_table):
                                st.session_state.dat_table.pop(idx)
                                deleted_count += 1
                        
                        # Đánh dấu các key đã bị xóa thủ công (không tự động thêm lại)
                        if 'dat_deleted_keys' not in st.session_state:
                            st.session_state.dat_deleted_keys = set()
                        st.session_state.dat_deleted_keys.update(deleted_keys)
                        
                        # Lưu danh sách các key đã xóa vào file
                        try:
                            ensure_backup_dirs()
                            with open(DAT_DELETED_KEYS_FILE, 'w', encoding='utf-8') as f:
                                json.dump(list(st.session_state.dat_deleted_keys), f, ensure_ascii=False, indent=2)
                        except Exception as e:
                            pass
                        
                        # Xóa danh sách đã chọn
                        st.session_state.dat_selected_rows = []
                        
                        # Cập nhật STT
                        for i, row in enumerate(st.session_state.dat_table):
                            row['STT'] = i + 1
                        
                        # Lưu lại
                        save_dat_table()
                        st.success(f"✅ Đã xóa {deleted_count} dòng! Các dòng này sẽ không tự động thêm lại.")
                        st.rerun()
                    else:
                        st.warning("⚠️ Vui lòng chọn ít nhất một dòng để xóa!")
        
        # Loại bỏ trùng lặp một lần nữa trước khi hiển thị (xử lý triệt để)
        st.session_state.dat_table = deduplicate_dat_table(st.session_state.dat_table)

        
        # Hiển thị kết quả tra cứu lẻ nếu có
        if st.session_state.get('dat_results'):
            with st.expander(f"📥 Kết quả tìm kiếm lẻ ({len(st.session_state.dat_results)})", expanded=True):
                 st.dataframe(pd.DataFrame(st.session_state.dat_results), use_container_width=True)
                 
                 st.markdown("#### 🔍 Xem chi tiết phiên học")
                 students_with_phien_search = [row for row in st.session_state.dat_results if row.get('Phien_ID')]
                 
                 if students_with_phien_search:
                     options_search = {f"{r.get('Họ và tên', '')} - {r.get('CCCD', '')} (Khóa: {r.get('Khóa', '')})": r.get('Phien_ID') for r in students_with_phien_search}
                     col_p1, col_p2 = st.columns([3, 1])
                     with col_p1:
                         selected_student_search = st.selectbox("Chọn học viên từ kết quả:", list(options_search.keys()), key="select_student_search")
                     with col_p2:
                         st.write("")
                         st.write("")
                         btn_phien_search = st.button("Tra cứu phiên học", type="primary", use_container_width=True, key="btn_phien_search")
                         
                     if btn_phien_search:
                         with st.spinner("Đang tải dữ liệu phiên học..."):
                             phien_id = options_search[selected_student_search]
                             scraper_for_details = st.session_state.get('dat_scraper', DatScraper())
                             df_session, msg = scraper_for_details.get_detailed_sessions(phien_id, timeout=60)
                             
                             if not df_session.empty:
                                 st.success(f"Tải thành công chi tiết cho học viên!")
                                 display_detailed_sessions_ui(df_session)
                             else:
                                 st.error(f"Lỗi tải dữ liệu: {msg}")
                 else:
                     st.info("Không có dữ liệu ID Phiên học trong kết quả tìm kiếm này.")

        # Loại bỏ trùng lặp một lần nữa trước khi hiển thị (xử lý triệt để)
        if 'dat_selected_rows' not in st.session_state:
            st.session_state.dat_selected_rows = []
        
        # Cập nhật STT và tính lại Trạng thái
        for i, row in enumerate(st.session_state.dat_table):
            row['STT'] = i + 1
            # Tính lại Trạng thái
            khoa = str(row.get('Khóa', '')).strip()
            tong_km = row.get('Tổng km', '')
            tong_gio = row.get('Tổng giờ', '')
            dem = row.get('Đêm', '')
            row['Trạng thái'] = check_trang_thai_dat(khoa, tong_km, tong_gio, dem)
        
        # Chuyển sang DataFrame
        if st.session_state.dat_table:
            # Chuyển đổi tất cả giá trị sang string để đảm bảo tương thích với TextColumn
            dat_table_for_df = []
            for row in st.session_state.dat_table:
                if isinstance(row, dict):
                    row_copy = {}
                    for key, value in row.items():
                        # Chuyển tất cả giá trị sang string, tránh NaN
                        if pd.isna(value) or value is None:
                            row_copy[key] = ''
                        else:
                            row_copy[key] = str(value).strip()
                    dat_table_for_df.append(row_copy)
            
            df_dat = pd.DataFrame(dat_table_for_df)
            
            # Đảm bảo các cột cần thiết
            required_columns = ['STT', 'Họ và tên', 'Mã học viên', 'CCCD', 'Mã khoá', 'Ngày sinh', 'Khóa', 'Tổng km', 'Tổng giờ', 'Đêm', 'Trạng thái']
            for col in required_columns:
                if col not in df_dat.columns:
                    df_dat[col] = ''
                else:
                    # Đảm bảo cột là string type
                    df_dat[col] = df_dat[col].astype(str).replace('nan', '').replace('None', '')
            
            # Thêm cột checkbox "🗑️" vào đầu DataFrame
            if '🗑️' not in df_dat.columns:
                df_dat.insert(0, '🗑️', False)
            else:
                # Đảm bảo cột checkbox luôn là boolean
                df_dat['🗑️'] = df_dat['🗑️'].astype(bool)
            
            df_dat = df_dat[['🗑️'] + required_columns]
            
            # Cấu hình cột - tất cả đều là TextColumn vì đã chuyển sang string
            column_config = {
                '🗑️': st.column_config.CheckboxColumn(
                    '🗑️',
                    help="Chọn để xóa dòng này",
                    default=False,
                    width="small"
                ),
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
            
            # Hiển thị với data_editor
            edited_df = st.data_editor(
                df_dat,
                column_config=column_config,
                use_container_width=True,
                num_rows="dynamic",
                height=400,
                key="dat_table_editor"
            )
            
            # Xử lý xóa các dòng khi người dùng check vào ô 🗑️
            if '🗑️' in edited_df.columns:
                rows_to_delete = []
                for idx, row in edited_df.iterrows():
                    # Nếu checkbox được check (True), thêm vào danh sách xóa
                    if pd.notna(row['🗑️']) and row['🗑️'] == True:
                        rows_to_delete.append(idx)
                
                # Lưu danh sách các dòng đã chọn vào session_state
                st.session_state.dat_selected_rows = rows_to_delete
                
                # Nếu có dòng được chọn, hiển thị thông báo
                if rows_to_delete:
                    st.info(f"📌 Đã chọn {len(rows_to_delete)} dòng. Nhấn nút '🗑️ Xóa dòng đã chọn' ở trên để xóa.")
            
            # Cập nhật từ data_editor (bỏ qua cột 🗑️)
            if not edited_df.empty:
                # Loại bỏ cột checkbox trước khi xử lý
                df_without_checkbox = edited_df.drop(columns=['🗑️']) if '🗑️' in edited_df.columns else edited_df
                
                updated_table = []
                for _, row in df_without_checkbox.iterrows():
                    row_dict = {}
                    for col in required_columns:
                        value = row.get(col, '')
                        row_dict[col] = str(value).strip() if pd.notna(value) else ''
                    
                    # Tính lại Trạng thái
                    khoa = row_dict.get('Khóa', '')
                    tong_km = row_dict.get('Tổng km', '')
                    tong_gio = row_dict.get('Tổng giờ', '')
                    dem = row_dict.get('Đêm', '')
                    row_dict['Trạng thái'] = check_trang_thai_dat(khoa, tong_km, tong_gio, dem)
                    
                    updated_table.append(row_dict)
                
                # Loại bỏ trùng lặp ngay sau khi cập nhật từ data_editor
                updated_table = deduplicate_dat_table(updated_table)
                
                # Cập nhật STT
                for i, row in enumerate(updated_table):
                    row['STT'] = i + 1
                
                st.session_state.dat_table = updated_table
                save_dat_table()
        else:
            st.info("Chưa có dữ liệu. Vui lòng thêm dữ liệu từ Sheet 1.")

        # --- Tra cứu chi tiết phiên học ---
        st.markdown("---")
        st.markdown("### 🔍 Tra cứu chi tiết phiên học")
        
        # Filter students who have Phien_ID
        students_with_phien = [row for row in st.session_state.dat_table if row.get('Phien_ID')]
        
        if students_with_phien:
            options = {f"{r.get('STT')}. {r.get('Họ và tên')} - {r.get('CCCD')} (Khóa: {r.get('Khóa')})": r.get('Phien_ID') for r in students_with_phien}
            
            col_phien1, col_phien2 = st.columns([3, 1])
            with col_phien1:
                selected_student = st.selectbox("Chọn học viên", list(options.keys()))
            with col_phien2:
                # Add vertical space to align button with selectbox
                st.write("")
                st.write("")
                btn_phien = st.button("Tra cứu phiên học", type="primary", use_container_width=True)
                
            if btn_phien:
                with st.spinner("Đang tải dữ liệu phiên học từ máy chủ..."):
                    phien_id = options[selected_student]
                    scraper = DatScraper()
                    df_session, msg = scraper.get_detailed_sessions(phien_id, timeout=60)
                    
                    if not df_session.empty:
                        st.success("Tải dữ liệu thành công!")
                        display_detailed_sessions_ui(df_session)
                    else:
                        st.error(f"Lỗi tải dữ liệu: {msg}")
        elif st.session_state.dat_table:
            st.info("Chưa có ID phiên học. Hãy 'Tự động kiểm DAT' cho học viên để trích xuất dữ liệu.")

# Tab 1: Tổng hợp
with tab1:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700; text-shadow: 1px 1px 3px rgba(0,0,0,0.3);">🔄 Tổng hợp Dữ liệu</h2>
    </div>
    """, unsafe_allow_html=True)
    
    if st.session_state.dataframes:
        st.info(f"Đang có {len(st.session_state.dataframes)} file trong bộ nhớ. Bạn có thể tổng hợp chúng lại thành một bảng duy nhất để tra cứu.")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("➕ Tổng hợp Thêm", type="primary", use_container_width=True, help="Chỉ tổng hợp thêm các file mới chưa có trong bảng tổng hợp"):
                with st.spinner("Đang tổng hợp thêm..."):
                    st.session_state.combined_df = combine_dataframes(
                        st.session_state.dataframes, 
                        existing_df=st.session_state.combined_df
                    )
                    if st.session_state.combined_df is not None:
                        save_combined_df(st.session_state.combined_df)
                        st.success(f"Đã tổng hợp xong! Tổng cộng {len(st.session_state.combined_df)} dòng.")
        
        with col_btn2:
            if st.button("🔄 Làm mới & Tổng hợp lại", type="secondary", use_container_width=True, help="Xóa bảng tổng hợp cũ và đọc lại toàn bộ file từ đầu (Dùng khi cập nhật code hoặc sửa file)"):
                with st.spinner("Đang đọc lại toàn bộ file..."):
                    st.session_state.combined_df = combine_dataframes(st.session_state.dataframes, existing_df=None)
                    if st.session_state.combined_df is not None:
                        save_combined_df(st.session_state.combined_df)
                        st.success(f"Đã làm mới thành công! Đã đọc lại {len(st.session_state.combined_df)} dòng từ {len(st.session_state.dataframes)} file.")
        
        if st.session_state.combined_df is not None:
            st.subheader("Dữ liệu tổng hợp")
            
            # Hiển thị thông tin cơ bản
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Tổng số dòng", len(st.session_state.combined_df))
            with col2:
                st.metric("Tổng số cột", len(st.session_state.combined_df.columns))
            with col3:
                st.metric("Số file nguồn", st.session_state.combined_df['Nguồn_File'].nunique())
            
            
            # Lọc và hiển thị dữ liệu
            st.markdown("### Lọc dữ liệu")
            
            filter_col1, filter_col2 = st.columns(2)
            
            with filter_col1:
                file_filter = st.multiselect(
                    "Chọn file nguồn",
                    options=st.session_state.combined_df['Nguồn_File'].unique(),
                    default=st.session_state.combined_df['Nguồn_File'].unique()
                )
            
            with filter_col2:
                sheet_filter = st.multiselect(
                    "Chọn sheet",
                    options=st.session_state.combined_df['Sheet'].unique(),
                    default=st.session_state.combined_df['Sheet'].unique()
                )
            
            filtered_df = st.session_state.combined_df[
                (st.session_state.combined_df['Nguồn_File'].isin(file_filter)) &
                (st.session_state.combined_df['Sheet'].isin(sheet_filter))
            ]
            
            # Phân trang để tối ưu hiệu năng
            if len(filtered_df) > st.session_state.page_size:
                col_page1, col_page2, col_page3 = st.columns([1, 2, 1])
                with col_page2:
                    page_size_options = [50, 100, 200, 500, 1000]
                    selected_page_size = st.selectbox(
                        "Số dòng mỗi trang:",
                        options=page_size_options,
                        index=page_size_options.index(st.session_state.page_size) if st.session_state.page_size in page_size_options else 1,
                        key="page_size_selector"
                    )
                    st.session_state.page_size = selected_page_size
                
                total_pages = (len(filtered_df) + st.session_state.page_size - 1) // st.session_state.page_size
                current_page = st.session_state.current_page
                
                if current_page >= total_pages:
                    current_page = 0
                    st.session_state.current_page = 0
                
                col_nav1, col_nav2, col_nav3, col_nav4 = st.columns([1, 1, 2, 1])
                with col_nav1:
                    if st.button("⏮️ Đầu", disabled=current_page == 0):
                        st.session_state.current_page = 0
                        st.rerun()
                with col_nav2:
                    if st.button("◀️ Trước", disabled=current_page == 0):
                        st.session_state.current_page = max(0, current_page - 1)
                        st.rerun()
                with col_nav3:
                    st.markdown(f"<div style='text-align: center; padding-top: 0.5rem;'>Trang {current_page + 1}/{total_pages} ({len(filtered_df)} dòng)</div>", unsafe_allow_html=True)
                with col_nav4:
                    if st.button("Sau ▶️", disabled=current_page >= total_pages - 1):
                        st.session_state.current_page = min(total_pages - 1, current_page + 1)
                        st.rerun()
                
                # Hiển thị dữ liệu phân trang
                paginated_df, _, _ = paginate_dataframe(filtered_df, st.session_state.page_size, current_page)
                st.dataframe(paginated_df, use_container_width=True, height=400)
            else:
                st.dataframe(filtered_df, use_container_width=True, height=400)
            
    else:
        st.info("Vui lòng tải lên các file Excel ở sidebar để bắt đầu!")

# Tab 2: Báo cáo
with tab2:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #059669 0%, #10b981 50%, #34d399 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
        <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700; text-shadow: 1px 1px 3px rgba(0,0,0,0.3);">📜 Báo cáo Khóa Ghép</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # Auto-Sync Logic (Run whenever this section is reached)
    passed_students = [r for r in st.session_state.dat_table if r.get('Trạng thái') == 'Đạt']
    
    # Check if we need to auto-sync DAT(1)
    if not st.session_state.report_dat_1 or len(st.session_state.report_dat_1) != len(passed_students):
        st.session_state.report_dat_1 = passed_students
        save_dat_table_1()
    
    # Check if we need to auto-sync LT(1) 
    if not st.session_state.report_lt_1 or len(st.session_state.report_lt_1) != len(passed_students):
        new_lt = []
        for i, r in enumerate(passed_students):
            new_lt.append({
                'STT': i+1, 'Khóa': r.get('Mã khoá', '') or r.get('Khóa', ''), 'Tên': r.get('Họ và tên', ''), 
                'Ngày sinh': r.get('Ngày sinh', ''), 'Trạng thái': '', 
                'Điểm Đạo đức': '', 'Trạng thái Đạo đức': '',
                'Điểm Kỹ thuật': '', 'Trạng thái Kỹ thuật': '',
                'Điểm Cấu tạo': '', 'Trạng thái Cấu tạo': '',
                'Điểm PL1': '', 'Trạng thái PL1': '',
                'Điểm PL2': '', 'Trạng thái PL2': '',
                'Điểm PL3': '', 'Trạng thái PL3': '',
                'Điểm Mô phỏng': '', 'Trạng thái Mô phỏng': '',
                'Thời gian đạt': ''
            })
        st.session_state.report_lt_1 = new_lt
        save_lt_table()

    # Check if we need to auto-sync Cabin(1)
    if not st.session_state.report_cabin_1 or len(st.session_state.report_cabin_1) != len(passed_students):
        new_cabin = []
        for i, r in enumerate(passed_students):
            new_cabin.append({
                'STT': i+1, 'Họ và tên': r.get('Họ và tên', ''), 'Ngày sinh': r.get('Ngày sinh', ''), 
                'CCCD': r.get('CCCD', ''), 'KHÓA': r.get('Mã khoá', '') or r.get('Khóa', ''), 'GIỜ HỌC': '3h00', 
                'SỐ BÀI HỌC': '8', 'GHI CHÚ': 'Đáp ứng quy định'
            })
        st.session_state.report_cabin_1 = new_cabin
        save_cabin_table()

    # Filtering Section
    with st.expander("🔍 Lọc danh sách dự thi mẫu (Nhập 200 tên)", expanded=True):
        pasted_names = st.text_area("Dán danh sách tên học viên dự thi vào đây:", 
                                   value=st.session_state.final_exam_names,
                                   height=200, 
                                   placeholder="Nguyễn Văn A\nTrần Thị B\n...")
        if pasted_names != st.session_state.final_exam_names:
            st.session_state.final_exam_names = pasted_names
            
        if st.button("🚀 Lọc danh sách Dự thi (DAT 2, LT 2, Cabin 2)", type="primary"):
            from ai_utils import normalize_name
            target_names = [normalize_name(n) for n in pasted_names.split('\n') if n.strip()]
            
            if not target_names:
                st.warning("Vui lòng nhập tên học viên để lọc.")
            else:
                # Filter DAT
                st.session_state.dat_table_2 = [r for r in st.session_state.dat_table if normalize_name(r.get('Họ và tên', '')) in target_names]
                save_dat_table_2()
                
                # Filter LT
                st.session_state.lt_table_2 = [r for r in st.session_state.lt_table if normalize_name(r.get('Tên', '')) in target_names]
                save_lt_table_2()
                
                # Filter Cabin
                st.session_state.cabin_table_2 = [r for r in st.session_state.cabin_table if normalize_name(r.get('Họ và tên', '')) in target_names]
                save_cabin_table_2()
                
                st.success(f"Đã lọc xong! Tìm thấy {len(st.session_state.dat_table_2)} DAT, {len(st.session_state.lt_table_2)} LT, {len(st.session_state.cabin_table_2)} Cabin trùng khớp.")
                st.rerun()

    rep_tab_1, rep_tab_2 = st.tabs(["[1] Đủ điều kiện", "[2] Danh sách dự thi"])
    
    with rep_tab_1:
        dat1, lt1, cab1 = st.tabs(["DAT (1)", "LT (1)", "Cabin (1)"])
        with dat1:
            st.subheader("Báo cáo Kết quả DAT (Đủ điều kiện)")
            df_rep_dat = pd.DataFrame(st.session_state.report_dat_1)
            edited_dat_1 = st.data_editor(df_rep_dat, use_container_width=True, height=300, key="rep_dat_editor_1")
            if not df_rep_dat.equals(edited_dat_1):
                st.session_state.report_dat_1 = edited_dat_1.to_dict('records')
                save_dat_table_1()

        with lt1:
            col_title, col_reset = st.columns([4, 1])
            with col_title:
                st.subheader("Báo cáo Kết quả Lý thuyết (Đủ điều kiện)")
            with col_reset:
                if st.button("🔄 Làm mới bảng", help="Xóa sạch dữ liệu hiện tại để lấy lại bảng trống"):
                    st.session_state.report_lt_1 = []
                    st.rerun()
            
            # --- PHẦN MỚI: Tải file đối chiếu LT ---
            lt_file = st.file_uploader("➕ Cập nhật dữ liệu từ file Excel (.xlsx, .xls)", type=['xlsx', 'xls'], key="lt_file_uploader")
            
            # Hiển thị thông báo sau rerun (nếu có)
            if 'lt_update_msg' in st.session_state:
                st.success(st.session_state.lt_update_msg)
                
                # Hiển thị mẫu dữ liệu đã khớp để user kiểm tra xem có đúng "10" không
                if 'lt_sample_match' in st.session_state:
                    sm = st.session_state.lt_sample_match
                    with st.expander(f"🔎 Kiểm tra dữ liệu mẫu: {sm['name']}", expanded=True):
                        st.write("Dữ liệu tìm thấy trong file của bạn và đã điền vào bảng:")
                        st.json(sm['data'])
                
                if 'lt_found_cols' in st.session_state:
                    with st.expander("🔍 Chi tiết các cột đã đối chiếu", expanded=False):
                        for target, upload in st.session_state.lt_found_cols.items():
                            st.write(f"- Bảng **{target}** ← lấy từ cột `{upload}` trong file")
                
                if 'lt_not_found' in st.session_state and st.session_state.lt_not_found:
                    with st.expander(f"⚠️ Không tìm thấy {len(st.session_state.lt_not_found)} học viên", expanded=False):
                        st.write(", ".join(st.session_state.lt_not_found))
                
                # Dọn dẹp session state sau khi hiển thị
                del st.session_state.lt_update_msg
                if 'lt_not_found' in st.session_state: del st.session_state.lt_not_found
                if 'lt_found_cols' in st.session_state: del st.session_state.lt_found_cols
                if 'lt_sample_match' in st.session_state: del st.session_state.lt_sample_match

            if lt_file:
                # Kiểm tra để tránh loop vô tận: chỉ xử lý nếu file mới khác file vừa xử lý xong
                file_id = f"{lt_file.name}_{lt_file.size}"
                if st.session_state.get('last_lt_file_id') != file_id:
                    with st.spinner("Đang đối chiếu dữ liệu..."):
                        from excel_processor import normalize_date
                        from ai_utils import normalize_name_robust, remove_accents
                        import re
                        
                        sheets_data = load_excel_file(lt_file)
                        if sheets_data:
                            df_upload = None
                            for s_name, s_df in sheets_data.items():
                                if not s_df.empty:
                                    df_upload = s_df
                                    break
                            
                            if df_upload is not None:
                                upload_cols = df_upload.columns.tolist()
                                col_map = {}
                                
                                # Keywords mở rộng cho Tên và Ngày sinh
                                for c in upload_cols:
                                    cl = str(c).lower().strip()
                                    if any(kw in cl for kw in ['họ và tên', 'họ tên', 'tên học viên', 'ho va ten', 'ten hoc vien', 'fullname', 'tên', 'ho ten', 'hv']): 
                                        if 'Tên' not in col_map: col_map['Tên'] = c
                                    if any(kw in cl for kw in ['ngày sinh', 'ngay sinh', 'birth', 'dob', 'năm sinh', 'namsinh', 'ns', 'birthdate']): 
                                        if 'Ngày sinh' not in col_map: col_map['Ngày sinh'] = c

                                # Nếu tìm thấy cột Ngày sinh, ưu tiên lấy các cột tiếp theo theo vị trí
                                if 'Ngày sinh' in col_map:
                                    try:
                                        dob_idx = upload_cols.index(col_map['Ngày sinh'])
                                        # Danh mục cột đích theo thứ tự chính xác 1:1: Trạng thái học viên -> các cặp (Điểm, Trạng thái) môn -> thời gian đạt
                                        target_order = [
                                            'Trạng thái', 
                                            'Điểm Đạo đức', 'Trạng thái Đạo đức',
                                            'Điểm Kỹ thuật', 'Trạng thái Kỹ thuật',
                                            'Điểm Cấu tạo', 'Trạng thái Cấu tạo',
                                            'Điểm PL1', 'Trạng thái PL1',
                                            'Điểm PL2', 'Trạng thái PL2',
                                            'Điểm PL3', 'Trạng thái PL3',
                                            'Điểm Mô phỏng', 'Trạng thái Mô phỏng',
                                            'Thời gian đạt'
                                        ]
                                        # Map từng cột tiếp theo vào col_map
                                        for offset, t_col in enumerate(target_order):
                                            idx = dob_idx + 1 + offset
                                            if idx < len(upload_cols):
                                                col_map[t_col] = upload_cols[idx]
                                                # Dừng lại nếu tên cột hiện tại chứa từ khóa "thời gian" hoặc "ngày đạt"
                                                cur_cl = str(upload_cols[idx]).lower()
                                                if any(kw in cur_cl for kw in ['thời gian', 'ngay dat', 'tg dat']):
                                                    break
                                    except: pass

                                # Keywords dự phòng cho các cột chưa map được (để đảm bảo tối đa khả năng lấy data)
                                backup_kws = {
                                    'Điểm Đạo đức': ['đạo đức', 'vhgt', 'daodd', 'dd'],
                                    'Điểm Kỹ thuật': ['kỹ thuật', 'ky thuat', 'kyt', 'kt'],
                                    'Điểm Cấu tạo': ['cấu tạo', 'cau tao', 'ct'],
                                    'Điểm PL1': ['pl1', 'luật', 'phap luat 1'],
                                    'Điểm PL2': ['pl2', 'biển báo', 'phap luat 2'],
                                    'Điểm PL3': ['pl3', 'xử lý', 'phap luat 3'],
                                    'Điểm Mô phỏng': ['mô phỏng', 'mo phong', 'mp'],
                                    'Thời gian đạt': ['thời gian đạt', 'ngay dat', 'tg dat']
                                }
                                for t_col, kws in backup_kws.items():
                                    if t_col not in col_map:
                                        for c in upload_cols:
                                            cl_no_acc = remove_accents(str(c).lower())
                                            if any(kw in cl_no_acc for kw in kws):
                                                col_map[t_col] = c
                                                break

                                if 'Tên' not in col_map:
                                    st.error("❌ Không tìm thấy cột Họ và Tên trong file tải lên. Hãy đảm bảo file có tiêu đề đúng.")
                                else:
                                    updated_count = 0
                                    not_found_names = []
                                    current_report = st.session_state.report_lt_1.copy()
                                    
                                    for row in current_report:
                                        target_name_normalized = normalize_name_robust(row.get('Tên', ''))
                                        target_dob = normalize_date(row.get('Ngày sinh', ''))
                                        
                                        # Tìm khớp trong file upload
                                        matched_row = None
                                        for _, u_row in df_upload.iterrows():
                                            u_name_val = u_row.get(col_map['Tên'], '')
                                            if not u_name_val or str(u_name_val).lower() == 'nan': continue
                                            
                                            u_name_normalized = normalize_name_robust(u_name_val)
                                            u_dob = normalize_date(u_row.get(col_map.get('Ngày sinh', ''), ''))
                                            
                                            if u_name_normalized == target_name_normalized:
                                                # Đối chiếu ngày sinh nếu cả 2 đều có
                                                if not target_dob or not u_dob or u_dob == target_dob:
                                                    matched_row = u_row
                                                    break
                                        
                                        if matched_row is not None:
                                            updated_count += 1
                                            for target_col, upload_col in col_map.items():
                                                if target_col not in ['Tên', 'Ngày sinh']:
                                                    val = str(matched_row[upload_col]).strip()
                                                    if val and val.lower() != 'nan':
                                                        # Xử lý nếu giá trị là chữ (Đạt/Không đạt/Vắng) thay vì số
                                                        is_status_text = any(kw in val.lower() for kw in ['đạt', 'không đạt', 'vắng', 'vắng thi', 'hoãn'])
                                                        
                                                        if 'Điểm' in target_col:
                                                            status_col = target_col.replace('Điểm', 'Trạng thái')
                                                            if is_status_text:
                                                                row[status_col] = val
                                                                row[target_col] = "" # Không để chữ "Đạt" vào cột điểm
                                                            else:
                                                                row[target_col] = val
                                                                # Tự động tính trạng thái từ điểm số
                                                                try:
                                                                    score_str = re.sub(r'[^0-9.]', '', val)
                                                                    if score_str:
                                                                        score = float(score_str)
                                                                        row[status_col] = 'Đạt' if score >= 5 else 'Không đạt'
                                                                    else:
                                                                        row[status_col] = 'Đạt' if val else ''
                                                                except: pass
                                                        else:
                                                            # Cột Trạng thái (overall) hoặc Thời gian đạt
                                                            row[target_col] = val
                                        else:
                                            not_found_names.append(row.get('Tên', ''))
                                    
                                    st.session_state.report_lt_1 = current_report
                                    save_lt_table()
                                    
                                    # Lưu thông báo và đánh dấu đã xử lý xong file này
                                    st.session_state.last_lt_file_id = file_id
                                    st.session_state.lt_update_msg = f"✅ Đã cập nhật thành công cho {updated_count} học viên!"
                                    st.session_state.lt_found_cols = {target: upload for target, upload in col_map.items() if target not in ['Tên', 'Ngày sinh']}
                                    st.session_state.lt_not_found = not_found_names
                                    
                                    # Thêm mẫu dữ liệu của học viên đầu tiên được khớp để user kiểm tra
                                    if updated_count > 0:
                                        first_matched_name = ""
                                        first_matched_data = {}
                                        for row in current_report:
                                            if row.get('Tên', '') not in not_found_names:
                                                first_matched_name = row.get('Tên', '')
                                                for target_col in col_map:
                                                    if target_col not in ['Tên', 'Ngày sinh']:
                                                        first_matched_data[target_col] = row.get(target_col, '')
                                                break
                                        st.session_state.lt_sample_match = {"name": first_matched_name, "data": first_matched_data}
                                    
                                    st.rerun()
                            else:
                                st.warning("⚠️ File trống hoặc không có dữ liệu hợp lệ.")
                        else:
                            st.error("❌ Không thể đọc file. Vui lòng kiểm tra lại định dạng file Excel.")

            df_lt = pd.DataFrame(st.session_state.report_lt_1)
            edited_lt = st.data_editor(df_lt, use_container_width=True, num_rows="dynamic", height=400, key="lt_editor_1")
            if not df_lt.equals(edited_lt):
                st.session_state.report_lt_1 = edited_lt.to_dict('records')
                save_lt_table()

        with cab1:
            st.subheader("Báo cáo Kết quả CABIN (Đủ điều kiện)")
            df_cabin = pd.DataFrame(st.session_state.report_cabin_1)
            edited_cabin = st.data_editor(df_cabin, use_container_width=True, num_rows="dynamic", height=300, key="cabin_editor_1")
            if not df_cabin.equals(edited_cabin):
                st.session_state.report_cabin_1 = edited_cabin.to_dict('records')
                save_cabin_table()

    with rep_tab_2:
        dat2, lt2, cab2 = st.tabs(["DAT (2)", "LT (2)", "Cabin (2)"])
        with dat2:
            st.subheader("Báo cáo Kết quả DAT (Dành cho Dự thi)")
            df_rep_dat_2 = pd.DataFrame(st.session_state.dat_table_2)
            edited_dat_2 = st.data_editor(df_rep_dat_2, use_container_width=True, height=300, key="rep_dat_editor_2")
            if not df_rep_dat_2.equals(edited_dat_2):
                st.session_state.dat_table_2 = edited_dat_2.to_dict('records')
                save_dat_table_2()
        
        with lt2:
            st.subheader("Báo cáo Kết quả Lý thuyết (Dành cho Dự thi)")
            df_lt_2 = pd.DataFrame(st.session_state.lt_table_2)
            edited_lt_2 = st.data_editor(df_lt_2, use_container_width=True, num_rows="dynamic", height=400, key="lt_editor_2")
            if not df_lt_2.equals(edited_lt_2):
                st.session_state.lt_table_2 = edited_lt_2.to_dict('records')
                save_lt_table_2()
        
        with cab2:
            st.subheader("Báo cáo Kết quả CABIN (Dành cho Dự thi)")
            df_cabin_2 = pd.DataFrame(st.session_state.cabin_table_2)
            edited_cabin_2 = st.data_editor(df_cabin_2, use_container_width=True, num_rows="dynamic", height=300, key="cabin_editor_2")
            if not df_cabin_2.equals(edited_cabin_2):
                st.session_state.cabin_table_2 = edited_cabin_2.to_dict('records')
                save_cabin_table_2()

    st.markdown("---")
    col_exp1, col_exp2 = st.columns([2, 1])
    with col_exp1:
        khoa_ghep_input = st.text_input("Tên khóa ghép (ví dụ: C1K15):", placeholder="Nhập tên khóa để hiển thị trên tiêu đề báo cáo")
    with col_exp2:
        st.write("") # Spacer
        st.write("") # Spacer
        report_bytes = export_combined_report_excel(
            {
                'dat_1': st.session_state.report_dat_1,
                'lt_1': st.session_state.report_lt_1,
                'cabin_1': st.session_state.report_cabin_1,
                'dat_2': st.session_state.dat_table_2,
                'lt_2': st.session_state.lt_table_2,
                'cabin_2': st.session_state.cabin_table_2
            },
            khoa_ghep=khoa_ghep_input
        )
        if report_bytes:
            st.download_button(
                label="📥 Xuất Báo cáo Khóa ghép (Chuẩn)",
                data=report_bytes,
                file_name=f"Bao_cao_KhoaGhep_{khoa_ghep_input if khoa_ghep_input else 'General'}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True,
                type="primary"
            )

# Hiển thị footer
show_footer()


