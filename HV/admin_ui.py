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
    
    cols = st.columns(3)
    cols[0].markdown(f'<div class="admin-stat-card"><h3>👥 Tổng User</h3><h2>{total}</h2><p>/ 200</p></div>', unsafe_allow_html=True)
    cols[1].markdown(f'<div class="admin-stat-card"><h3>✅ Hoạt động</h3><h2>{active}</h2></div>', unsafe_allow_html=True)
    cols[2].markdown(f'<div class="admin-stat-card" style="border-color: #f59e0b"><h3>⏳ Chờ duyệt</h3><h2 style="color: #f59e0b">{pending}</h2></div>', unsafe_allow_html=True)
    
    st.divider()
    
    tabs = st.tabs(["👤 Tài khoản hoạt động", "✨ Duyệt đăng ký", "🚩 Nhật ký vi phạm"])
    
    # --- TAB 1: ACTIVE ACCOUNTS ---
    with tabs[0]:
        st.subheader("📋 Danh sách thành viên")
        active_list = [u for u in users if u.get('is_active')]
        if not active_list:
            st.info("Chưa có tài khoản nào hoạt động.")
        else:
            for u in active_list:
                username = u.get('username')
                expires = u.get('expires_at', 'N/A')
                if expires != 'N/A':
                    try:
                        exp_dt = datetime.fromisoformat(expires.replace('Z', '+00:00')).strftime("%d/%m/%Y")
                    except: exp_dt = expires
                else: exp_dt = "N/A"
                
                with st.expander(f"👤 {username} (Hết hạn: {exp_dt})"):
                    c1, c2, c3 = st.columns([2, 1, 1])
                    with c1:
                        st.markdown(f"**ID Thiết bị:** `{u.get('device_id', 'Chưa khóa')}`")
                        st.markdown(f"**Đăng nhập cuối:** `{u.get('last_login', 'Chưa có')}`")
                    
                    with c2:
                        if st.button("➕ Hết hạn +30 ngày", key=f"add_{username}"):
                            if db_supabase.update_expiration(username, 30):
                                st.success("Đã gia hạn!")
                                st.rerun()
                        if st.button("➖ Hết hạn -30 ngày", key=f"sub_{username}"):
                            if db_supabase.update_expiration(username, -30):
                                st.success("Đã trừ ngày!")
                                st.rerun()
                                
                    with c3:
                        if st.button("🔄 Reset Thiết bị", key=f"res_{username}"):
                            if db_supabase.update_user(username, {"device_id": None}):
                                st.success("Đã reset!")
                                st.rerun()
                        if st.button("🔒 Khóa User", key=f"lock_{username}", type="secondary"):
                            if db_supabase.update_user(username, {"is_active": False}):
                                st.warning("Đã khóa!")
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
