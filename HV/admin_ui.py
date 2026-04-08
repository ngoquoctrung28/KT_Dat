import streamlit as st
import pandas as pd
from datetime import datetime
from core.supabase_manager import db_supabase

def show_admin_dashboard():
    """Premium Admin Dashboard for User Management"""
    st.title("🛠️ Quản trị hệ thống DAT")
    
    # Custom CSS for Admin Cards
    st.markdown("""
    <style>
    .admin-stat-card {
        padding: 1.5rem;
        border-radius: 12px;
        background: #1e293b;
        border: 1px solid #334155;
        text-align: center;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Stats Overview
    users = db_supabase.get_all_users()
    total = len(users)
    active = len([u for u in users if u.get('is_active')])
    pending = len([u for u in users if not u.get('is_active') and not u.get('last_login')])
    locked = total - active - pending
    
    cols = st.columns(4)
    cols[0].markdown(f'<div class="admin-stat-card"><h3>👥 Tổng User</h3><h2>{total}</h2><p>/ 200</p></div>', unsafe_allow_html=True)
    cols[1].markdown(f'<div class="admin-stat-card" style="border-color: #10b981"><h3>✅ Hoạt động</h3><h2 style="color: #10b981">{active}</h2></div>', unsafe_allow_html=True)
    cols[2].markdown(f'<div class="admin-stat-card" style="border-color: #f59e0b"><h3>⏳ Chờ duyệt</h3><h2 style="color: #f59e0b">{pending}</h2></div>', unsafe_allow_html=True)
    cols[3].markdown(f'<div class="admin-stat-card" style="border-color: #ef4444"><h3>🔒 Đã khóa</h3><h2 style="color: #ef4444">{locked}</h2></div>', unsafe_allow_html=True)
    
    st.divider()
    
    tabs = st.tabs(["👥 Quản lý Thành viên", "✨ Duyệt đăng ký", "🚩 Nhật ký vi phạm"])
    
    # --- TAB 1: MEMBERSHIP MANAGEMENT ---
    with tabs[0]:
        st.subheader("📋 Danh sách thành viên")
        # Show all users who have been approved (either currently active OR have a login history)
        member_list = [u for u in users if u.get('is_active') or u.get('last_login')]
        
        if not member_list:
            st.info("Chưa có tài khoản nào được kích hoạt.")
        else:
            for u in member_list:
                username = u.get('username')
                expires = u.get('expires_at', 'N/A')
                is_active = u.get('is_active', False)
                last_login = u.get('last_login')
                
                # Determine Badge & Status
                status_badge = "✅ Hoạt động"
                if not is_active:
                    status_badge = "🔒 Đã khóa"
                
                # Check Expiry
                exp_dt_str = "N/A"
                if expires != 'N/A':
                    try:
                        exp_dt = datetime.fromisoformat(expires.replace('Z', '+00:00'))
                        exp_dt_str = exp_dt.strftime("%d/%m/%Y")
                        if exp_dt.astimezone() < datetime.now().astimezone() and is_active:
                            status_badge = "⏳ Hết hạn"
                    except: exp_dt_str = expires

                # --- DATE FORMATTER ---
                def format_vn_date(iso_str):
                    if not iso_str or iso_str == "N/A": return "Chưa có"
                    try:
                        dt = datetime.fromisoformat(iso_str.replace('Z', '+00:00'))
                        days = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
                        day_vn = days[dt.weekday()]
                        return dt.strftime(f"%H:%M - {day_vn}, %d/%m/%Y")
                    except: return iso_str

                with st.expander(f"👤 {username} | {status_badge} (Hết hạn: {exp_dt_str})"):
                    c1, c2, c3 = st.columns([2, 1, 1])
                    with c1:
                        st.markdown(f"**ID Thiết bị:** `{u.get('device_id', 'Chưa khóa')}`")
                        formatted_login = format_vn_date(last_login)
                        st.markdown(f"**Đăng nhập cuối:** <code style='letter-spacing: 2px; color: #f59e0b;'>{formatted_login}</code>", unsafe_allow_html=True)
                    
                    with c2:
                        if st.button("➕ Gia hạn +30 ngày", key=f"add_{username}"):
                            if db_supabase.update_expiration(username, 30):
                                st.success("Đã gia hạn!")
                                st.rerun()
                        if st.button("➖ Trừ -30 ngày", key=f"sub_{username}"):
                            if db_supabase.update_expiration(username, -30):
                                st.success("Đã trừ ngày!")
                                st.rerun()
                                
                    with c3:
                        if st.button("🔄 Reset Thiết bị", key=f"res_{username}"):
                            if db_supabase.update_user(username, {"device_id": None}):
                                st.success("Đã reset!")
                                st.rerun()
                        
                        if is_active:
                            if st.button("🔒 Khóa User", key=f"lock_{username}", type="secondary"):
                                if db_supabase.update_user(username, {"is_active": False}):
                                    st.warning("Đã khóa!")
                                    st.rerun()
                        else:
                            if st.button("🔓 Mở khóa", key=f"unlock_{username}", type="primary"):
                                if db_supabase.update_user(username, {"is_active": True}):
                                    st.success("Đã mở khóa!")
                                    st.rerun()
                                    
                        if st.button("🗑️ Xóa Vĩnh viễn", key=f"del_{username}", type="primary"):
                            st.session_state[f"confirm_del_{username}"] = True
                        
                        if st.session_state.get(f"confirm_del_{username}"):
                            st.error(f"⚠️ Xác nhận xóa tài khoản {username}?")
                            if st.button("XÁC NHẬN XÓA", key=f"real_del_{username}"):
                                if db_supabase.delete_user(username, manual_confirm=True):
                                    st.error("Đã xóa vĩnh viễn!")
                                    st.session_state[f"confirm_del_{username}"] = False
                                    st.rerun()
                            if st.button("Hủy", key=f"cancel_del_{username}"):
                                st.session_state[f"confirm_del_{username}"] = False
                                st.rerun()

    # --- TAB 2: PENDING APPROVAL ---
    with tabs[1]:
        st.subheader("🆕 Yêu cầu đăng ký mới")
        pending_list = [u for u in users if not u.get('is_active') and not u.get('last_login')]
        if not pending_list:
            st.success("Không có yêu cầu nào đang chờ.")
        else:
            for p in pending_list:
                u_name = p.get('username')
                created = p.get('created_at', 'N/A')[:10]
                with st.container(border=True):
                    col_p1, col_p2 = st.columns([3, 1])
                    with col_p1:
                        st.markdown(f"**Tài khoản:** `{u_name}`")
                        st.markdown(f"**Ngày đăng ký:** `{created}`")
                    with col_p2:
                        if st.button("✅ Duyệt", key=f"app_{u_name}"):
                            if db_supabase.update_expiration(u_name, 30):
                                st.success(f"Đã duyệt {u_name}")
                                st.rerun()
                        if st.button("❌ Từ chối", key=f"rej_{u_name}", type="secondary"):
                            st.session_state[f"confirm_rej_{u_name}"] = True
                            
                        if st.session_state.get(f"confirm_rej_{u_name}"):
                            st.warning(f"Từ chối và xóa yêu cầu của {u_name}?")
                            if st.button("XÁC NHẬN TỪ CHỐI", key=f"real_rej_{u_name}"):
                                if db_supabase.delete_user(u_name, manual_confirm=True):
                                    st.session_state[f"confirm_rej_{u_name}"] = False
                                    st.rerun()
                            if st.button("Hủy", key=f"cancel_rej_{u_name}"):
                                st.session_state[f"confirm_rej_{u_name}"] = False
                                st.rerun()

    # --- TAB 3: VIOLATION LOG ---
    with tabs[2]:
        st.subheader("🚩 Cảnh báo đăng nhập đa thiết bị")
        violation_list = [u for u in users if u.get('violation_log')]
        if not violation_list:
            st.info("Chưa ghi nhận hành vi vi phạm nào.")
        else:
            for v in violation_list:
                with st.expander(f"⚠️ Vi phạm: {v.get('username')}"):
                    st.code(v.get('violation_log'), language="text")
                    if st.button("Clear Log", key=f"clr_{v.get('username')}"):
                        db_supabase.update_user(v.get('username'), {"violation_log": None})
                        st.rerun()

    # Sidebar Admin Info
    with st.sidebar:
        st.success("💎 ADMIN MODE")
        if st.button("🚪 Đăng xuất Admin", use_container_width=True):
            st.session_state.authenticated = False
            st.rerun()
