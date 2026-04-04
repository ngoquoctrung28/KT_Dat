    import streamlit as st
    import pandas as pd
    from datetime import datetime
    import json
    import time
    
    from styles import apply_custom_styles
    from dat_utils import DatScraper
    from excel_processor import check_trang_thai_dat
    from ai_utils import normalize_name
    from data_manager import load_dat_table, save_dat_table, DAT_TABLE_FILE
    
    # Import user management modules
    try:
        from db_utils import (
            create_user, authenticate_user, approve_user, reject_user,
            get_pending_users, get_active_users, update_user, delete_user,
            disable_user, get_notifications, mark_notification_read,
            send_notification
        )
        USER_MANAGEMENT_AVAILABLE = True
    except ImportError:
        USER_MANAGEMENT_AVAILABLE = False
        print("Warning: User management modules not available")
    
    # Cấu hình tài khoản đăng nhập cho trang DAT
    DAT_LOGIN_USERS = {
        "admin": "admin123",
        "dat_user": "dat2024",
        "tra_cuu": "dat123"
    }
    
    def init_dat_session_state():
        """Khởi tạo session state cho trang DAT"""
        if 'user_dat_logged_in' not in st.session_state:
            st.session_state.user_dat_logged_in = False
        if 'user_dat_current_user' not in st.session_state:
            st.session_state.user_dat_current_user = None
        if 'user_dat_table' not in st.session_state:
            st.session_state.user_dat_table = []
        if 'user_dat_courses' not in st.session_state:
            st.session_state.user_dat_courses = {"ALL": "Tất cả các khóa"}
        if 'user_dat_scraper' not in st.session_state:
            st.session_state.user_dat_scraper = None
        if 'user_dat_search_results' not in st.session_state:
            st.session_state.user_dat_search_results = []
        if 'user_dat_selected_rows' not in st.session_state:
            st.session_state.user_dat_selected_rows = []
        if 'user_dat_deleted_keys' not in st.session_state:
            st.session_state.user_dat_deleted_keys = set()
    
    
    def show_account_management():
        """Hiển thị tab quản lý tài khoản"""
        if not USER_MANAGEMENT_AVAILABLE:
            st.warning("⚠️ Hệ thống quản lý tài khoản không khả dụng.")
            return
        
        st.markdown("### 👤 Quản lý tài khoản")
        
        # Check for notifications
        notifications = get_notifications(unread_only=True)
        if notifications:
            with st.expander(f"🔔 Thông báo ({len(notifications)})", expanded=True):
                for notif in notifications:
                    col1, col2 = st.columns([4, 1])
                    with col1:
                        st.info(f"**{notif['type']}**: {notif['message']}")
                    with col2:
                        if st.button("✓ Đã đọc", key=f"read_{notif['id']}"):
                            mark_notification_read(notif['id'])
                            st.rerun()
        
        # Create tabs for 3 sections
        tab1, tab2, tab3 = st.tabs(["✅ Tài khoản đang hoạt động", "⏳ Tài khoản chờ phê duyệt", "➕ Tạo tài khoản trực tiếp"])
        
        # === TAB 1: Active Accounts ===
        with tab1:
            st.markdown("#### Tài khoản đang hoạt động")
            
            active_users = get_active_users()
            if active_users:
                for user in active_users:
                    with st.container():
                        col1, col2, col3, col4, col5 = st.columns([2, 2, 1.5, 2, 2])
                        
                        with col1:
                            st.write(f"**{user['username']}**")
                        with col2:
                            st.write(user['full_name'])
                        with col3:
                            st.write(user['role'])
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
        
        # === TAB 2: Pending Accounts ===
        with tab2:
            st.markdown("#### Tài khoản chờ phê duyệt")
            
            pending_users = get_pending_users()
            if pending_users:
                for user in pending_users:
                    with st.container():
                        col1, col2, col3, col4, col5 = st.columns([2, 2, 2, 1.5, 1.5])
                        
                        with col1:
                            st.write(f"**{user['username']}**")
                        with col2:
                            st.write(user['full_name'])
                        with col3:
                            st.write(user['email'] or "Không có email")
                        with col4:
                            st.write(f"📅 {user['created_at'][:10] if user['created_at'] else 'N/A'}")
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
        
        # === TAB 3: Create Account Directly ===
        with tab3:
            st.markdown("#### Tạo tài khoản trực tiếp")
            
            with st.form("create_account_form"):
                new_username = st.text_input("👤 Tên đăng nhập *", placeholder="Nhập username")
                new_password = st.text_input("🔑 Mật khẩu *", type="password", placeholder="Nhập mật khẩu")
                new_fullname = st.text_input("👤 Họ và tên *", placeholder="Nhập họ tên đầy đủ")
                new_phone = st.text_input("📱 Số điện thoại", placeholder="Nhập số điện thoại")
                new_role = st.selectbox("🔰 Quyền", ["user", "admin"], index=0)
                
                submitted = st.form_submit_button("➕ Tạo tài khoản", type="primary")
                
                if submitted:
                    if not new_username or not new_password or not new_fullname:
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
                            status='active'  # Directly active for admin-created accounts
                        )
                        
                        if success:
                            st.success(f"✅ {message}")
                            time.sleep(1)
                            st.rerun()
                        else:
                            st.error(f"❌ {message}")
    
    
    def display_detailed_sessions_ui(df_session):
        """Hiển thị chi tiết phiên học"""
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
        """Loại bỏ trùng lặp trong bảng DAT"""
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
    
    
    def run_full_dat_lookup(only_missing=False):
        """Tra cứu DAT cho toàn bộ học viên"""
        if not st.session_state.user_dat_table:
            return 0, 0
    
        total_students = len(st.session_state.user_dat_table)
        progress_bar = st.progress(0)
        status_text = st.empty()
        log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)
    
        updated_count = 0
        skipped_count = 0
    
        scraper = st.session_state.user_dat_scraper
        if not scraper:
            scraper = DatScraper()
            st.session_state.user_dat_scraper = scraper
    
        if not st.session_state.user_dat_logged_in:
            with log_container:
                st.error("❌ Chưa đăng nhập vào hệ thống DAT")
            return 0, 0
    
        for idx, student in enumerate(st.session_state.user_dat_table):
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
                    st.session_state.user_dat_table[idx].update({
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
    
    
    def show_login_page():
        """Hiển thị trang đăng nhập"""
        st.markdown("""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); 
                    padding: 2rem; border-radius: 16px; margin: 2rem auto; max-width: 400px;
                    box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.5), 0 8px 10px -6px rgba(0, 0, 0, 0.4);
                    border: 1px solid rgba(71, 85, 105, 0.5);">
            <div style="text-align: center; margin-bottom: 1.5rem;">
                <div style="font-size: 3rem; margin-bottom: 0.5rem;">🔐</div>
                <h2 style="color: #e2e8f0; margin: 0; font-size: 1.5rem; font-weight: 700;">Đăng nhập Tra cứu DAT</h2>
                <p style="color: #94a3b8; margin-top: 0.5rem; font-size: 0.9rem;">Vui lòng nhập tài khoản và mật khẩu</p>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            with st.form("login_form", clear_on_submit=False):
                username = st.text_input("👤 Tài khoản", placeholder="Nhập tài khoản", key="login_username")
                password = st.text_input("🔑 Mật khẩu", type="password", placeholder="Nhập mật khẩu", key="login_password")
    
                submitted = st.form_submit_button("🔓 Đăng nhập", use_container_width=True, type="primary")
    
                if submitted:
                    if username in DAT_LOGIN_USERS and DAT_LOGIN_USERS[username] == password:
                        st.session_state.user_dat_logged_in = True
                        st.session_state.user_dat_current_user = username
                        st.success("✅ Đăng nhập thành công!")
                        st.rerun()
                    else:
                        st.error("❌ Tài khoản hoặc mật khẩu không đúng!")
    
        st.markdown("""
        <div style="text-align: center; margin-top: 2rem; color: #64748b; font-size: 0.8rem;">
            <p>🔒 Hệ thống Tra cứu DAT - Chỉ dành cho người dùng được cấp quyền</p>
            <p><a href="/" target="_self" style="color: #60a5fa; text-decoration: none;">⬅️ Quay về Trang chủ</a></p>
        </div>
        """, unsafe_allow_html=True)
    
    
    def show_dat_lookup_page():
        """Hiển thị trang tra cứu DAT đầy đủ chức năng"""
        # Header
        st.markdown("""
        <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); 
                    padding: 1rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.05);
                    border: 1px solid rgba(71, 85, 105, 0.5);">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <h1 style="color: #e2e8f0; margin: 0; font-size: 1.8rem; font-weight: 700; text-shadow: 1px 1px 3px rgba(0,0,0,0.5);">
                        📋 Tra cứu DAT
                    </h1>
                    <p style="color: #94a3b8; margin: 0.3rem 0 0 0; font-size: 0.9rem;">
                        Hệ thống tra cứu thông tin học viên DAT
                    </p>
                </div>
                <div style="text-align: right;">
                    <p style="color: #64748b; margin: 0; font-size: 0.8rem;">
                        👤 {user}
                    </p>
                    <p style="color: #10b981; margin: 0.2rem 0 0 0; font-size: 0.75rem;">
                        ✅ Đã đăng nhập
                    </p>
                </div>
            </div>
        </div>
        """.format(user=st.session_state.user_dat_current_user), unsafe_allow_html=True)
    
        # Sidebar
        with st.sidebar:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); 
                        padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;
                        box-shadow: 0 2px 4px rgba(0,0,0,0.4);
                        border: 1px solid rgba(59, 130, 246, 0.3);">
                <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700;">🌐 Kết nối DAT</h3>
            </div>
            """, unsafe_allow_html=True)
    
            if st.button("🔗 Đăng nhập DAT Website", type="primary", use_container_width=True):
                with st.spinner("Đang kết nối tới hệ thống DAT..."):
                    if st.session_state.user_dat_scraper is None:
                        st.session_state.user_dat_scraper = DatScraper()
                    scraper = st.session_state.user_dat_scraper
                    success, msg = scraper.login()
                    if success:
                        st.session_state.user_dat_logged_in = True
                        st.session_state.user_dat_courses.update(scraper.get_courses())
                        st.success("✅ Đã kết nối tới hệ thống DAT")
                        st.rerun()
                    else:
                        st.error(f"❌ Không thể kết nối: {msg}")
    
            if st.session_state.user_dat_logged_in:
                st.info("💡 Đã kết nối hệ thống DAT")
    
                col1, col2 = st.columns(2)
                with col1:
                    if st.button("🚀 Kiểm Nhanh", use_container_width=True, key="btn_fast"):
                        if not st.session_state.user_dat_table:
                            st.warning("Bảng DAT trống.")
                        else:
                            updated, skipped = run_full_dat_lookup(only_missing=True)
                            if updated > 0:
                                st.success(f"✅ Cập nhật {updated} học viên.")
                            st.rerun()
    
                with col2:
                    if st.button("🔄 Kiểm Tất cả", use_container_width=True, key="btn_all"):
                        if not st.session_state.user_dat_table:
                            st.warning("Bảng DAT trống.")
                        else:
                            updated, skipped = run_full_dat_lookup(only_missing=False)
                            if updated > 0:
                                st.success(f"✅ Cập nhật {updated} học viên.")
                            st.rerun()
    
            st.markdown("---")
    
            if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
                st.session_state.user_dat_logged_in = False
                st.session_state.user_dat_current_user = None
                st.session_state.user_dat_scraper = None
                st.rerun()
    
            st.markdown("---")
            st.markdown("<p style='color: #64748b; font-size: 0.8rem;'><a href='/' target='_self' style='color: #60a5fa;'>⬅️ Quay về Trang chủ</a></p>", unsafe_allow_html=True)
    
        # Main content with tabs
        if USER_MANAGEMENT_AVAILABLE:
            tab1, tab2 = st.tabs(["📊 Bảng Thông tin", "👤 Quản lý tài khoản"])
            
            with tab1:
                show_dat_main_content()
            
            with tab2:
                show_account_management()
        else:
            show_dat_main_content()
    
    
    def show_dat_main_content():
        """Main DAT content - search and table"""
    
        # Load dữ liệu từ file
        if not st.session_state.user_dat_table:
            loaded = load_dat_table()
            if loaded:
                st.session_state.user_dat_table = loaded
    
        # === TAB TRA CỨU LẺ ===
        st.markdown("### 🔍 Tra cứu lẻ")
    
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            search_query = st.text_input("Nhập CCCD hoặc Tên:", placeholder="VD: 092206004072 hoặc Nguyễn Văn A", key="search_query")
        with col2:
            course_options = ["Tất cả các khóa"] + [f"{v} ({k})" for k, v in st.session_state.user_dat_courses.items() if k != "ALL"]
            selected_course_display = st.selectbox("Chọn khóa học:", course_options, key="search_course")
            selected_course = "ALL"
            if selected_course_display != "Tất cả các khóa":
                for k, v in st.session_state.user_dat_courses.items():
                    if f"{v} ({k})" == selected_course_display:
                        selected_course = k
                        break
        with col3:
            st.write("")
            st.write("")
            if st.button("🔎 Tra cứu", type="primary", use_container_width=True):
                if not search_query.strip():
                    st.warning("Vui lòng nhập CCCD hoặc Tên!")
                elif not st.session_state.user_dat_logged_in:
                    st.error("Vui lòng đăng nhập DAT Website trước!")
                else:
                    with st.spinner("Đang tra cứu..."):
                        scraper = st.session_state.user_dat_scraper
                        results, msg = scraper.search_student(selected_course, search_query.strip())
                        if results:
                            st.session_state.user_dat_search_results = results
                            st.success(f"✅ Tìm thấy {len(results)} kết quả!")
                        else:
                            st.warning(f"⚠️ Không tìm thấy kết quả: {msg}")
    
        # Hiển thị kết quả tra cứu lẻ
        if st.session_state.user_dat_search_results:
            with st.expander(f"📥 Kết quả tìm kiếm ({len(st.session_state.user_dat_search_results)})", expanded=True):
                df_results = pd.DataFrame(st.session_state.user_dat_search_results)
                st.dataframe(df_results, use_container_width=True)
    
                # Thêm nút thêm vào bảng DAT
                if st.button("➕ Thêm tất cả vào bảng DAT", type="primary"):
                    added = 0
                    for result in st.session_state.user_dat_search_results:
                        # Kiểm tra trùng lặp
                        name = result.get('Họ và tên', '')
                        khoa = result.get('Khóa', '')
                        is_dup = False
                        for row in st.session_state.user_dat_table:
                            if row.get('Họ và tên') == name and row.get('Khóa') == khoa:
                                is_dup = True
                                break
    
                        if not is_dup:
                            new_row = {
                                'STT': len(st.session_state.user_dat_table) + 1,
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
                            st.session_state.user_dat_table.append(new_row)
                            added += 1
    
                    save_dat_table()
                    st.success(f"✅ Đã thêm {added} học viên vào bảng DAT!")
                    st.rerun()
    
                # Tra cứu chi tiết phiên học
                st.markdown("#### 🔍 Xem chi tiết phiên học")
                students_with_phien = [r for r in st.session_state.user_dat_search_results if r.get('Phien_ID')]
    
                if students_with_phien:
                    options = {f"{r.get('Họ và tên', '')} - {r.get('CCCD', '')}": r.get('Phien_ID') for r in students_with_phien}
                    col_p1, col_p2 = st.columns([3, 1])
                    with col_p1:
                        selected_student = st.selectbox("Chọn học viên:", list(options.keys()), key="select_phien")
                    with col_p2:
                        st.write("")
                        st.write("")
                        if st.button("Tra cứu phiên", type="primary", use_container_width=True):
                            with st.spinner("Đang tải dữ liệu..."):
                                phien_id = options[selected_student]
                                scraper = st.session_state.get('user_dat_scraper', DatScraper())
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
            if st.button("🚀 Lấy dữ liệu DAT", type="primary", use_container_width=True):
                if not st.session_state.user_dat_logged_in:
                    st.error("Vui lòng đăng nhập DAT Website trước!")
                else:
                    with st.spinner("Đang lấy dữ liệu..."):
                        updated, skipped = run_full_dat_lookup()
                        if updated > 0:
                            st.success(f"✅ Đã cập nhật {updated} học viên!")
                        else:
                            st.warning("⚠️ Không có dữ liệu mới.")
                        st.rerun()
        with col3:
            if st.button("🗑️ Xóa dòng đã chọn", type="secondary", use_container_width=True):
                if 'user_dat_selected_rows' in st.session_state and st.session_state.user_dat_selected_rows:
                    rows_to_delete = sorted(st.session_state.user_dat_selected_rows, reverse=True)
                    for idx in rows_to_delete:
                        if 0 <= idx < len(st.session_state.user_dat_table):
                            st.session_state.user_dat_table.pop(idx)
    
                    for i, row in enumerate(st.session_state.user_dat_table):
                        row['STT'] = i + 1
    
                    save_dat_table()
                    st.session_state.user_dat_selected_rows = []
                    st.success(f"✅ Đã xóa {len(rows_to_delete)} dòng!")
                    st.rerun()
                else:
                    st.warning("⚠️ Vui lòng chọn ít nhất một dòng!")
    
        # Loại bỏ trùng lặp
        st.session_state.user_dat_table = deduplicate_dat_table(st.session_state.user_dat_table)
    
        # Cập nhật STT và tính Trạng thái
        for i, row in enumerate(st.session_state.user_dat_table):
            row['STT'] = i + 1
            khoa = str(row.get('Khóa', '')).strip()
            tong_km = row.get('Tổng km', '')
            tong_gio = row.get('Tổng giờ', '')
            dem = row.get('Đêm', '')
            row['Trạng thái'] = check_trang_thai_dat(khoa, tong_km, tong_gio, dem)
    
        # Hiển thị bảng
        if st.session_state.user_dat_table:
            dat_table_for_df = []
            for row in st.session_state.user_dat_table:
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
                key="dat_table_editor"
            )
    
            # Xử lý xóa dòng
            if '🗑️' in edited_df.columns:
                rows_to_delete = []
                for idx, row in edited_df.iterrows():
                    if pd.notna(row['🗑️']) and row['🗑️'] == True:
                        rows_to_delete.append(idx)
                st.session_state.user_dat_selected_rows = rows_to_delete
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
    
                st.session_state.user_dat_table = updated_table
                save_dat_table()
        else:
            st.info("Chưa có dữ liệu. Hãy tra cứu và thêm học viên!")
    
        # === TRA CỨU CHI TIẾT PHIÊN HỌC ===
        st.markdown("---")
        st.markdown("### 🔍 Tra cứu chi tiết phiên học")
    
        students_with_phien = [row for row in st.session_state.user_dat_table if row.get('Phien_ID')]
    
        if students_with_phien:
            options = {f"{r.get('STT')}. {r.get('Họ và tên')} - {r.get('CCCD')} (Khóa: {r.get('Khóa')})": r.get('Phien_ID') for r in students_with_phien}
    
            col_phien1, col_phien2 = st.columns([3, 1])
            with col_phien1:
                selected_student = st.selectbox("Chọn học viên:", list(options.keys()), key="phien_select")
            with col_phien2:
                st.write("")
                st.write("")
                if st.button("Tra cứu phiên học", type="primary", use_container_width=True):
                    with st.spinner("Đang tải dữ liệu..."):
                        phien_id = options[selected_student]
                        scraper = DatScraper()
                        df_session, msg = scraper.get_detailed_sessions(phien_id, timeout=60)
                        if not df_session.empty:
                            st.success("✅ Tải dữ liệu thành công!")
                            display_detailed_sessions_ui(df_session)
                        else:
                            st.error(f"❌ Lỗi: {msg}")
        elif st.session_state.user_dat_table:
            st.info("ℹ️ Chưa có ID phiên học. Hãy 'Lấy dữ liệu DAT' để trích xuất dữ liệu.")
    
    
    # ==================== MAIN ====================
    st.set_page_config(
        page_title="Tra cứu DAT",
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    apply_custom_styles()
    init_dat_session_state()
    
    if not st.session_state.user_dat_logged_in:
        show_login_page()
    else:
        show_dat_lookup_page()
    
