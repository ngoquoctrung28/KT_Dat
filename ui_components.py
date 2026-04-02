import streamlit as st
import pandas as pd

def show_header():
    """Hiển thị header đồng nhất cho ứng dụng"""
    st.markdown('<div class="main-header">🚀 HỆ THỐNG QUẢN LÝ ĐÀO TẠO & DAT</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Tối ưu hóa quy trình kiểm tra và đối chiếu dữ liệu học viên</div>', unsafe_allow_html=True)

def show_stats_card(label, value, delta=None, icon="📊"):
    """Hiển thị card thống kê đẹp mắt"""
    st.markdown(f"""
        <div class="stats-card">
            <div style="font-size: 0.8rem; color: #64748b;">{icon} {label}</div>
            <div style="font-size: 1.5rem; font-weight: 700; color: #1e293b; margin: 5px 0;">{value}</div>
            {f'<div style="font-size: 0.75rem; color: #10b981;">↑ {delta}</div>' if delta else ''}
        </div>
    """, unsafe_allow_html=True)

def show_footer():
    """Hiển thị footer của ứng dụng"""
    st.markdown("""
        <div class="footer">
            <p>© 2024 Hệ thống Quản lý Đào tạo - Phiên bản Tối ưu 2.0</p>
        </div>
    """, unsafe_allow_html=True)

def paginate_dataframe(df, page_size, page_number):
    """Phân trang cho dataframe để tối ưu hiển thị"""
    if df is None or df.empty:
        return pd.DataFrame(), 0, 0
    start_idx = page_number * page_size
    end_idx = min(start_idx + page_size, len(df))
    return df.iloc[start_idx:end_idx], start_idx, end_idx
