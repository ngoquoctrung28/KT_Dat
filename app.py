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
    DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE,
    get_available_backups, backup_all_tables, load_backup_session, delete_backup_session,
    clear_current_session_data, process_excel_bytes_to_state, force_resync_all_files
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
from session_manager import (
    get_device_id, session_monitor, force_logout, 
    handle_device_check, register_user_device
)
from db_utils import (
    authenticate_user, register_user, get_pending_users, 
    get_all_users, update_user_role_status, get_notifications,
    mark_notification_read
)
import db_utils

import concurrent.futures
import extra_streamlit_components as etc
import time

# --- DIALOGS FOR SESSION MANAGEMENT ---

@st.dialog("Tạo bảng mới")
def dialog_new_table():
    st.write("Bạn có muốn sao lưu dữ liệu hiện tại trước khi tạo bảng mới không?")
    session_name = st.text_input("Tên khóa sao lưu (ví dụ: C1K15):", placeholder="Nhập tên khóa để lưu")
    
    from data_manager import get_available_backups, backup_all_tables, delete_backup_session, \
        save_student_table, save_dat_table, save_lt_table, save_cabin_table, \
        save_dat_table_1, save_dat_table_2, save_lt_table_2, save_cabin_table_2
        
    backups = get_available_backups()
    if len(backups) >= 5:
        st.warning("⚠️ Giới hạn 5 khóa đã đạt. Vui lòng xóa bớt khóa cũ bên dưới nếu bạn muốn lưu khóa mới.")
        for b in backups:
            col1, col2 = st.columns([3, 1])
            col1.write(f"📁 {b['name']} ({b['created_at']})")
            if col2.button("Xóa", key=f"del_limit_{b['name']}"):
                delete_backup_session(b['name'])
                st.rerun()
    
    col1, col2 = st.columns(2)
    if col1.button("Xác nhận lưu & Tạo mới", type="primary", use_container_width=True):
        if not session_name:
            st.error("Vui lòng nhập tên khóa để sao lưu!")
        elif len(backups) >= 5:
            st.error("Số lượng khóa đã đầy (tối đa 5). Hãy xóa bớt bên trên.")
        else:
            success, msg = backup_all_tables(session_name)
            if success:
                # Toàn bộ logic xóa SQLite + JSON + Memory nằm trong hàm này
                success_clear, msg_clear = clear_current_session_data()
                if success_clear:
                    st.success(f"{msg} {msg_clear}")
                    st.rerun()
                else:
                    st.error(msg_clear)
            else:
                st.error(msg)
    
    if col2.button("Chỉ tạo mới (Không lưu)", use_container_width=True):
        success_clear, msg_clear = clear_current_session_data()
        if success_clear:
            st.success(msg_clear)
            st.rerun()
        else:
            st.error(msg_clear)

@st.dialog("Tìm kiếm tên khóa")
def dialog_search_backups():
    from data_manager import get_available_backups, load_backup_session, delete_backup_session
    backups = get_available_backups()
    if not backups:
        st.info("Chưa có khóa nào được sao lưu.")
    else:
        st.write(f"Đang có {len(backups)}/5 khóa đã sao lưu:")
        for i, b in enumerate(backups):
            with st.container(border=True):
                col1, col2, col3 = st.columns([3, 1, 1])
                col1.write(f"**{b['name']}**")
                col1.caption(f"📅 {b['created_at']}")
                if col2.button("Mở", key=f"open_{b['name']}_{i}", use_container_width=True):
                    success, msg = load_backup_session(b['name'])
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
                if col3.button("Xóa", key=f"del_search_{b['name']}_{i}", use_container_width=True):
                    success, msg = delete_backup_session(b['name'])
                    if success:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
    
    if st.button("Đóng", use_container_width=True):
        st.rerun()


def show_auth_page():
    
    st.markdown("""
    <div style="text-align: center; margin-bottom: 2rem;">
        <h1 style="border-bottom: none; font-size: 2.5rem;">🚀 Hệ thống Quản lý DAT</h1>
        <p style="color: #94a3b8; font-size: 1.1rem;">Nền tảng quản lý đào tạo lái xe chuyên nghiệp</p>
    </div>
    """, unsafe_allow_html=True)
    
    auth_tab1, auth_tab2 = st.tabs(["🔐 Đăng nhập", "📝 Đăng ký tài khoản"])
    
    with auth_tab1:
        with st.form("login_form"):
            username = st.text_input("Tên đăng nhập")
            password = st.text_input("Mật khẩu", type="password")
            remember = st.checkbox("Ghi nhớ đăng nhập", value=True)
            submit = st.form_submit_button("ĐĂNG NHẬP")
            
        if submit:
            if not username or not password:
                st.error("Vui lòng nhập đầy đủ thông tin")
            else:
                success, user, msg = authenticate_user(username, password)
                if success:
                    register_user_device(user['id'])
                    st.session_state.user_id = user['id']
                    st.session_state.username = user['username']
                    st.session_state.user_role = user['role']
                    
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
                        
    with auth_tab2:
        st.info("💡 Tài khoản mới cần được Admin phê duyệt trước khi có thể sử dụng.")
        with st.form("register_form"):
            new_user = st.text_input("Tên đăng nhập (viết liền, không dấu)")
            new_pass = st.text_input("Mật khẩu (*)", type="password")
            confirm_pass = st.text_input("Xác nhận mật khẩu (*)", type="password")
            full_name = st.text_input("Họ và tên (*)")
            cccd = st.text_input("Số CCCD (*)")
            phone = st.text_input("Số điện thoại (*)")
            email = st.text_input("Email")
            
            reg_submit = st.form_submit_button("GỬI YÊU CẦU ĐĂNG KÝ")
            
        if reg_submit:
            if not all([new_user, new_pass, full_name, cccd, phone]):
                st.error("Vui lòng điền các trường bắt buộc (*)")
            elif new_pass != confirm_pass:
                st.error("Mật khẩu xác nhận không khớp")
            else:
                reg_success, reg_msg = register_user(new_user, new_pass, full_name, phone, email, cccd)
                if reg_success:
                    st.success(reg_msg)
                else:
                    st.error(reg_msg)
    
    st.stop()

# --- ADMIN USER MANAGEMENT UI ---
def show_user_management():
    st.header("👥 Quản lý Tài khoản & Phân quyền")
    
    mgt_tab1, mgt_tab2, mgt_tab3 = st.tabs(["✅ Đang hoạt động", "⏳ Chờ duyệt", "⚠️ Cảnh báo & Thông báo"])
    
    with mgt_tab1:
        # Search Box for Users
        search_query = st.text_input("🔍 Tìm kiếm người dùng", placeholder="Nhập tên đăng nhập, họ tên hoặc CCCD...")
        
        users = get_all_users(exclude_status='pending')
        
        if not users:
            st.info("Chưa có người dùng nào hoạt động.")
        else:
            # Filter users based on search
            if search_query:
                users = [u for u in users if 
                        search_query.lower() in str(u['username']).lower() or
                        search_query.lower() in str(u['full_name']).lower() or
                        search_query.lower() in str(u.get('cccd', '')).lower()]
            
            # Pagination Logic for 200+ users
            items_per_page = 20
            total_pages = (len(users) - 1) // items_per_page + 1
            
            if total_pages > 1:
                page = st.number_input("Trang", min_value=1, max_value=total_pages, value=1)
            else:
                page = 1
                
            start_idx = (page - 1) * items_per_page
            end_idx = start_idx + items_per_page
            paged_users = users[start_idx:end_idx]
            
            if not paged_users and users:
                st.warning("Không tìm thấy người dùng phù hợp.")
            else:
                df_users = pd.DataFrame(paged_users)
                # Reorder and rename columns for display
                df_display = df_users[['username', 'full_name', 'cccd', 'role', 'status', 'phone', 'last_activity']].copy()
                df_display.columns = ['Username', 'Họ tên', 'CCCD', 'Quyền', 'Trạng thái', 'SĐT', 'Hoạt động cuối']
                
                st.dataframe(df_display, use_container_width=True)
                st.caption(f"Hiển thị {len(paged_users)}/{len(users)} người dùng")
            
            st.markdown("---")
            col1, col2, col3 = st.columns(3)
            with col1:
                # Use searchable selectbox if many users
                selected_user = st.selectbox("Chọn người dùng để thao tác", [u['username'] for u in users], key="select_user_mgt")
            
            user_data = next((u for u in users if u['username'] == selected_user), None)
            if user_data:
                with col2:
                    st.markdown(f"**Cập nhật: {user_data['username']}**")
                    new_role = st.selectbox("Quyền", ["user", "admin"], index=0 if user_data['role']=='user' else 1, key=f"role_{user_data['id']}")
                    if st.button("Cập nhật Quyền", use_container_width=True):
                        if update_user_role_status(user_data['id'], role=new_role):
                            st.success("Đã cập nhật quyền!")
                            st.rerun()
                with col3:
                    st.markdown("<br>", unsafe_allow_html=True)
                    new_status = st.selectbox("Trạng thái", ["active", "locked"], index=0 if user_data['status']=='active' else 1, key=f"status_{user_data['id']}")
                    if st.button("Cập nhật Trạng thái", use_container_width=True):
                        if update_user_role_status(user_data['id'], status=new_status):
                            st.success("Đã cập nhật trạng thái!")
                            st.rerun()
                
                # Nút xóa tài khoản - CHỈ ADMIN CÓ QUYỀN XÓA
                st.markdown("<br>", unsafe_allow_html=True)
                with st.expander("🛑 Vùng nguy hiểm"):
                    if st.button("🗑️ XÓA VĨNH VIỄN TÀI KHOẢN", type="primary", use_container_width=True):
                        if user_data['role'] == 'admin' and user_data['username'] == 'admin':
                            st.error("Không thể xóa tài khoản Admin hệ thống!")
                        else:
                            from db_utils import delete_user
                            if delete_user(user_data['id']):
                                st.success(f"Đã xóa vĩnh viễn tài khoản {user_data['username']}")
                                time.sleep(1)
                                st.rerun()
                            else:
                                st.error("Lỗi khi xóa tài khoản!")

    with mgt_tab2:
        pending = get_pending_users()
        if not pending:
            st.info("Không có yêu cầu đăng ký nào đang chờ.")
        else:
            for p in pending:
                with st.expander(f"👤 {p['full_name']} (@{p['username']}) - {p['created_at']}"):
                    st.write(f"**CCCD:** {p['cccd']} | **SĐT:** {p['phone']} | **Email:** {p['email']}")
                    p_col1, p_col2 = st.columns(2)
                    if p_col1.button("DUYỆT", key=f"app_{p['id']}"):
                        if update_user_role_status(p['id'], status='active'):
                            st.success(f"Đã duyệt tài khoản {p['username']}")
                            st.rerun()
                    if p_col2.button("TỪ CHỐI & XÓA", key=f"rej_{p['id']}"):
                        from db_utils import delete_user
                        if delete_user(p['id']):
                            st.success(f"Đã từ chối và xóa tài khoản {p['username']} để giải phóng bộ nhớ.")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error("Lỗi khi xóa yêu cầu!")

    with mgt_tab3:
        # System Health & Stats first
        with st.container(border=True):
            st.markdown("### 🛠️ Trạng thái Hệ thống")
            stats = db_utils.get_db_stats()
            
            h_col1, h_col2, h_col3 = st.columns(3)
            h_col1.metric("Tổng User", stats['users_total'])
            h_col2.metric("Đang hoạt động", stats['users_active'])
            h_col3.metric("Chờ duyệt", stats['users_pending'], delta_color="inverse")
            
            # Persistence Check
            from config_utils import IS_RENDER
            if IS_RENDER:
                st.success("✅ **Trình trạng lưu trữ:** Bền vững (Volume /data)")
            else:
                st.warning("⚠️ **Trình trạng lưu trữ:** Cục bộ (File sẽ bị mất nếu chuyển đổi thư mục hoặc cài lại)")
            
            st.info(f"📂 **Đường dẫn DB:** `{db_utils.DB_PATH}`")
            
        st.markdown("---")
        st.markdown("### 📩 Thông báo mới")
        notifs = get_notifications()
        if not notifs:
            st.info("Không có thông báo nào.")
        else:
            for n in notifs:
                color = "🔴" if n['type'] == 'device_conflict' else "🔵"
                icon = "🚨" if n['type'] == 'device_conflict' else "📩"
                st.markdown(f"""
                <div style="padding: 10px; border-radius: 5px; background: rgba(255,255,255,0.05); margin-bottom: 10px; border-left: 4px solid {'#ef4444' if n['type']=='device_conflict' else '#3b82f6'};">
                    <span style="font-size: 1.2rem;">{icon}</span> {n['message']} <br/>
                    <small style="color: #64748b;">{n['created_at']} | Khách: {n['username'] or 'N/A'}</small>
                </div>
                """, unsafe_allow_html=True)
            if st.button("Xóa tất cả thông báo"):
                # Logic to mark all as read or delete
                pass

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
        return 0, 0
        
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
            return 0, 0
            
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
        # Ghi chú: KHÔNG tự động gọi run_full_dat_lookup() ở đây
        # vì đây là tác vụ nặng (gọi website DAT) sẽ gây lag nghiêm trọng.
        # Admin cần nhấn nút "Tự động kiểm DAT" thủ công để cập nhật.

# Apply styles and initialize
setup_page_config()
apply_custom_styles()
init_session_state()

# Start authentication cycle
session_monitor()
if not st.session_state.get('user_id'):
    show_auth_page()

# --- ROLE-BASED ACCESS CONTROL ---
user_role = st.session_state.get('user_role', 'user')

if user_role == 'user':
    st.info("👋 Chào mừng bạn! Đang chuyển hướng đến trang Tra cứu DAT...")
    time.sleep(1)
    st.switch_page("pages/Tra_cuu_DAT.py")
    st.stop()

# --- ADMIN FLOW ---

# Sync from Git-Dữ liệu folder on startup only when Admin is logged in
if getattr(st.session_state, 'first_load_sync_done', False) == False:
    from data_manager import sync_from_du_lieu_folder
    with st.spinner("Đang đồng bộ hệ thống tệp tin tự động (Lần đầu)..."):
        sync_from_du_lieu_folder()
    st.session_state.first_load_sync_done = True

show_header()
with st.sidebar:
    st.markdown("""
    <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem; box-shadow: 0 2px 4px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
        <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">📁 Quản lý File</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Nút Đăng xuất
    if st.button("🚪 ĐĂNG XUẤT", use_container_width=True, type="secondary"):
        from session_manager import force_logout
        force_logout()
        st.rerun()
    
    st.markdown("---")
    
    # --- PHẦN KHÔI PHỤC: QUẢN LÝ FILE XLS ---
    uploaded_files = st.file_uploader(
        "➕ Thêm file dữ liệu (.xls, .xlsx)",
        type=["xls", "xlsx"],
        accept_multiple_files=True,
        key="uploader_main"
    )
    
    if uploaded_files:
        if 'processed_uploads' not in st.session_state:
            st.session_state.processed_uploads = set()
            
        new_imported = False
        for uploaded_file in uploaded_files:
            file_id = getattr(uploaded_file, 'file_id', uploaded_file.name + str(uploaded_file.size))
            if file_id in st.session_state.processed_uploads:
                continue
                
            with st.spinner(f"Đang xử lý file {uploaded_file.name}..."):
                try:
                    file_bytes = uploaded_file.read()
                    success, msg = process_excel_bytes_to_state(file_bytes, uploaded_file.name)
                    if success:
                        st.session_state.processed_uploads.add(file_id)
                        # Invalidate hash caches để sync & dedup chạy lại với data mới
                        if 'last_student_table_hash' in st.session_state:
                            del st.session_state['last_student_table_hash']
                        st.session_state.need_deduplicate_dat = True
                        st.toast(f"✅ {msg}", icon="🎉")
                        new_imported = True
                    else:
                        st.error(msg)
                except Exception as e:
                    import traceback
                    st.error(f"Lỗi khi xử lý file {uploaded_file.name}: {e}\n\n{traceback.format_exc()}")
        
        if new_imported:
            st.rerun()

    # Hiển thị danh sách file đã tải
    with st.expander("📋 Danh sách file đã tải", expanded=False):
        if not st.session_state.dataframes and os.path.exists(UPLOADED_FILES_DIR):
            files = [f for f in os.listdir(UPLOADED_FILES_DIR) if f.lower().endswith(('.xlsx', '.xls'))]
            if files:
                if st.button("📂 Hiện danh sách file"):
                    for fn in files:
                        sheets = load_excel_file(os.path.join(UPLOADED_FILES_DIR, fn))
                        if sheets: st.session_state.dataframes[fn] = sheets
                    st.rerun()
            else:
                st.caption("Chưa có file nào.")
        
        if st.session_state.dataframes:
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
            value=st.session_state.sync_config.get('sync_enabled', False),
            help="Tự động đồng bộ dữ liệu lên Cloud mỗi 10 phút"
        )
        st.session_state.sync_config['sync_enabled'] = sync_enabled
        
        if st.button("🔄 ĐỒNG BỘ LẠI TOÀN BỘ", use_container_width=True, help="Quét lại tất cả file trong thư mục uploaded_files và Dữ liệu để cập nhật danh sách học viên."):
            with st.spinner("Đang đồng bộ lại toàn bộ dữ liệu..."):
                success, msg = force_resync_all_files()
                if success:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)
        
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

    # Trang Tra cứu DAT hiện đã tích hợp thành một Trang trong ứng dụng
    st.markdown("---")
    if st.button("📋 MỞ TRANG TRA CỨU", use_container_width=True):
        st.switch_page("pages/Tra_cuu_DAT.py")

# Main content
tab0, tab1, tab2, tab_mgt = st.tabs(["Bảng Thông tin", "Tổng hợp", "Báo cáo", "👤 Quản lý Tài khoản"])

# Tab Quản lý Tài khoản (Chỉ dành cho Admin)
with tab_mgt:
    show_user_management()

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
                if st.session_state.combined_df is None or st.session_state.combined_df.empty:
                    st.error("⚠️ Hệ thống hiện chưa có dữ liệu học viên!")
                    st.info("💡 Vui lòng upload file Excel vào sidebar (bên trái) hoặc kiểm tra thư mục 'Dữ liệu'.")
                    st.session_state['focus_name_input'] = True
                else:
                    khoa_exists = check_khoa_exists(st.session_state.combined_df, new_file.strip())
                    
                    if not khoa_exists:
                        st.error(f"⚠️ Khóa '{new_file.strip()}' không tìm thấy trong dữ liệu Excel và courses.json!")
                        st.info("💡 Hãy đảm bảo bạn đã upload đúng file Excel hoặc nhập đúng mã khóa (VD: B.01K18). Thử bấm 'Đồng bộ lại' ở Sidebar nếu bạn vừa upload file mới.")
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
                save_student_table()
                st.session_state['focus_name_input'] = True
                st.rerun()
        
        with col_btn3:
            if st.button("🆕 Tạo bảng mới", help="Xóa dữ liệu hiện tại để tạo bảng mới (có tùy chọn sao lưu)"):
                dialog_new_table()
        
        with col_btn4:
            if st.button("🔍 Tìm kiếm tên khóa", help="Xem và mở lại các khóa đã sao lưu trước đó"):
                dialog_search_backups()

        # JavaScript tối ưu hoàn hảo để focus vào ô Họ và tên (Đã được dọn dẹp để tránh giật lag UI)
        if st.session_state.get('focus_name_input', False):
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
            
            # Áp dụng phân trang (Pagination)
            if 'student_page' not in st.session_state: st.session_state.student_page = 0
            page_size = 50
            total_pages = max(1, (len(df_to_show) + page_size - 1) // page_size)
            
            c_p1, c_p2, c_p3 = st.columns([1, 2, 1])
            with c_p2:
                page_input = st.number_input(f"Trang (1-{total_pages})", min_value=1, max_value=total_pages, value=st.session_state.student_page + 1)
                st.session_state.student_page = page_input - 1
            
            df_page, start_idx, end_idx = paginate_dataframe(df_to_show, page_size, st.session_state.student_page)
            st.caption(f"Hiển thị {start_idx + 1} - {end_idx} trong tổng số {len(df_to_show)} học viên.")
            
            # Hiển thị với data_editor để cho phép chỉnh sửa cột Thầy và chọn xóa - full màn hình
            edited_df = st.data_editor(
                df_page,
                column_config=column_config,
                use_container_width=True,
                height=500,  # Tối ưu hóa: Cố định chiều cao thay vì stretch để tránh liên tục tính toán lại layout
                key=f"student_table_editor_{st.session_state.student_page}"
            )
            
            # (Đã loại bỏ MutationObserver rác gây tràn bộ nhớ cho cột Thấy)
            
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
            df_to_show_without_delete = df_page.drop(columns=['🗑️']) if '🗑️' in df_page.columns else df_page
            
            # So sánh dữ liệu cũ và mới để phát hiện thay đổi
            old_table_str = str([dict(row) for _, row in df_to_show_without_delete.iterrows()])
            new_table_str = str([dict(row) for _, row in df_without_delete.iterrows()])
            
            if old_table_str != new_table_str:
                # Cập nhật thay đổi vào session_state (chỉ cập nhật những row đang hiển thị trên trang này)
                for idx, row in df_without_delete.iterrows():
                    row_dict = {}
                    for col in df_without_delete.columns:
                        if col != '🗑️':
                            value = row[col]
                            row_dict[col] = str(value).strip() if pd.notna(value) else ''
                    if idx < len(st.session_state.student_table):
                        st.session_state.student_table[idx].update(row_dict)
                
                # Tự động lưu ngay lập tức và cập nhật Excel
                save_student_table()
                st.toast("✅ Đã lưu thay đổi", icon="💾")
            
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
                df_dat_for_export = pd.DataFrame(st.session_state.dat_table) if st.session_state.get('dat_table') else None
                file_data_excel = export_to_excel(export_df, df_dat=df_dat_for_export, filename_prefix=f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
                if file_data_excel:
                    # Tự động sao lưu dữ liệu xuất
                    save_exported_data(export_df, 'excel')
                    st.download_button(
                        label="Tải file Excel (.xlsx)",
                        data=file_data_excel,
                        file_name=f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                        use_container_width=True
                    )
                else:
                    st.error("Không thể tạo file Excel. Vui lòng kiểm tra dữ liệu.")
            
            with col_exp2:
                file_data_csv = export_to_csv(export_df)
                if file_data_csv:
                    # Tự động sao lưu dữ liệu xuất
                    save_exported_data(export_df, 'csv')
                    st.download_button(
                        label="Tải file CSV (.csv)",
                        data=file_data_csv,
                        file_name=f"bang_thong_tin_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                        use_container_width=True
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
        
        # Tối ưu hóa: Chỉ loại bỏ trùng lặp khi cần thiết
        if getattr(st.session_state, 'need_deduplicate_dat', True):
            st.session_state.dat_table = deduplicate_dat_table(st.session_state.dat_table)
            st.session_state.need_deduplicate_dat = False
        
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
        
        # Tối ưu hóa hiệu năng: Chỉ chạy đồng bộ O(N^2) nếu student_table thực sự thay đổi
        if st.session_state.student_table and len(st.session_state.student_table) > 0:
            import hashlib
            # Bỏ STT ra khỏi hash vì STT có thể đổi mà không ảnh hưởng data
            table_str = str([{k: v for k, v in r.items() if k != 'STT'} for r in st.session_state.student_table])
            current_hash = hashlib.md5(table_str.encode()).hexdigest()
            
            if getattr(st.session_state, 'last_student_table_hash', None) != current_hash:
                sync_sheet1_to_sheet2()
                st.session_state.last_student_table_hash = current_hash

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
        
        # (Đã loại bỏ lệnh deduplicate_dat_table chạy vô điều kiện tại đây để tránh lag O(N^2))

        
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

        # Định dạng và chuẩn bị hiển thị dữ liệu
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
            
            # Áp dụng phân trang (Pagination)
            if 'dat_page' not in st.session_state: st.session_state.dat_page = 0
            page_size = 50
            total_pages = max(1, (len(df_dat) + page_size - 1) // page_size)
            
            c_p1, c_p2, c_p3 = st.columns([1, 2, 1])
            with c_p2:
                page_input = st.number_input(f"Trang DAT (1-{total_pages})", min_value=1, max_value=total_pages, value=st.session_state.dat_page + 1)
                st.session_state.dat_page = page_input - 1
            
            df_page, start_idx, end_idx = paginate_dataframe(df_dat, page_size, st.session_state.dat_page)
            st.caption(f"Hiển thị {start_idx + 1} - {end_idx} trong tổng số {len(df_dat)} dòng DAT.")
            
            # Hiển thị với data_editor
            edited_df = st.data_editor(
                df_page,
                column_config=column_config,
                use_container_width=True,
                height=500,  # Tối ưu hóa: Cố định chiều cao
                key=f"dat_table_editor_{st.session_state.dat_page}"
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
                df_without_checkbox = edited_df.drop(columns=['🗑️']) if '🗑️' in edited_df.columns else edited_df
                
                for idx, row in df_without_checkbox.iterrows():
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
                    
                    if idx < len(st.session_state.dat_table):
                        st.session_state.dat_table[idx].update(row_dict)
                
                # Cleanup session_state.dat_table STT and run deduplication
                st.session_state.dat_table = deduplicate_dat_table(st.session_state.dat_table)
                for i, r in enumerate(st.session_state.dat_table):
                    r['STT'] = i + 1
                    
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
    # PHẦN MỚI: Tích hợp Upload và Đồng bộ nhanh
    with st.expander("📤 Thêm file & Đồng bộ dữ liệu mới (XLS, XLSX)", expanded=False):
        up_col1, up_col2 = st.columns([3, 1])
        with up_col1:
            tab_files = st.file_uploader("📥 Chọn một hoặc nhiều file từ máy tính", type=['xls', 'xlsx'], accept_multiple_files=True, key="sync_tab_uploader")
        with up_col2:
            st.markdown("<br>", unsafe_allow_html=True)
            if st.button("🔄 Đồng bộ dữ liệu", type="primary", use_container_width=True, help="Tải file lên hệ thống và tự động cập nhật cơ sở dữ liệu"):
                if tab_files:
                    with st.spinner("Đang thực hiện đồng bộ toàn bộ..."):
                        if not os.path.exists(UPLOADED_FILES_DIR):
                            os.makedirs(UPLOADED_FILES_DIR)
                        
                        saved_files = []
                        for tf in tab_files:
                            target_path = os.path.join(UPLOADED_FILES_DIR, tf.name)
                            # Kiểm tra nếu tên file đã tồn tại và xử lý overwrite
                            if os.path.exists(target_path):
                                os.remove(target_path)
                            with open(target_path, "wb") as f_out:
                                f_out.write(tf.getbuffer())
                            saved_files.append(tf.name)
                        
                        # Gọi hàm đồng bộ toàn diện từ data_manager
                        sync_ok, sync_msg = force_resync_all_files()
                        if sync_ok:
                            st.success(f"✅ Đã tải lên {len(saved_files)} file thành công! {sync_msg}")
                            time.sleep(2)
                            st.rerun()
                        else:
                            st.error(sync_msg)
                else:
                    st.warning("⚠️ Vui lòng chọn ít nhất một file Excel (.xls hoặc .xlsx)")
    
    st.divider()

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


