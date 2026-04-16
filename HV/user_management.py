import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
from core.supabase_manager import db_supabase

def show_user_management_supabase():
    """Simplified Admin User Management (Supabase-backed)"""
    st.markdown("### 👤 Quản lý người dùng (Supabase)")
    
    users = db_supabase.get_all_users()
    count = len(users) if users else 0
    col1, col2, col3 = st.columns(3)
    col1.metric("Tổng User", f"{count}/200")
    active_users = len([u for u in users if u.get('is_active')])
    col2.metric("Đang hoạt động", active_users)
    pending_users = len([u for u in users if not u.get('is_active') and not u.get('last_login')])
    col3.metric("Chờ duyệt", pending_users)
    
    if count >= 200:
        st.error("⚠️ Đã đạt giới hạn 200 người dùng.")

    if users:
        df_users = pd.DataFrame(users)
        for idx, row in df_users.iterrows():
            with st.container():
                c1, c2, c3, c4 = st.columns([1, 1, 1, 2])
                c1.write(f"**{row['username']}**")
                c2.write(f"🎭 {row['role']}")
                status = "✅ Active" if row['is_active'] else "⏳ Pending/Locked"
                c3.write(status)
                
                with c4:
                    bc1, bc2, bc3, bc4 = st.columns(4)
                    if bc1.button("Duyệt", key=f"app_{row['username']}"):
                        db_supabase.update_user(row['username'], {"is_active": True})
                        st.rerun()
                    if bc2.button("Khóa", key=f"lock_{row['username']}"):
                        db_supabase.update_user(row['username'], {"is_active": False})
                        st.rerun()
                    if bc3.button("+30đ", key=f"ext_{row['username']}"):
                        new_expiry = (datetime.now() + timedelta(days=30)).isoformat()
                        db_supabase.update_user(row['username'], {"expires_at": new_expiry, "is_active": True})
                        st.rerun()
                    if bc4.button("Xóa", key=f"del_{row['username']}"):
                        db_supabase.delete_user(row['username'], manual_confirm=True)
                        st.rerun()
            st.divider()
