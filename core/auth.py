import streamlit as st
from core.supabase_manager import db_supabase, get_current_device_info

def show_auth_page():
    """Senior UI/UX Refactored Auth Portal - Performance Optimized Edition"""
    
    # 0. PERFORMANCE CACHING: Only calculate device info once per session
    if 'device_id_cache' not in st.session_state:
        ua, ip = get_current_device_info()
        st.session_state.device_id_cache = db_supabase.generate_device_id(ua, ip)
        st.session_state.ip_cache = ip
    
    device_id = st.session_state.device_id_cache
    ip = st.session_state.ip_cache

    # 1. LUXURY ARMOR CSS (Pure White, Amber Gold, Sapphire Blue)
    st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;600;700;800&display=swap');
    /* Lucide Icons */
    @import url('https://unpkg.com/lucide-static@latest/font/lucide.css');

    .stApp {
        background: radial-gradient(circle at 50% 0%, #0f172a 0%, #020617 100%) !important;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    [data-testid="stHeader"], footer { visibility: hidden !important; }
    .block-container { padding: 0 !important; }

    /* Centered Luxury Card */
    div[data-testid="stVerticalBlock"] > div:has(.auth-anchor) {
        background: rgba(15, 23, 42, 0.4) !important;
        backdrop-filter: blur(25px) !important;
        border-radius: 32px !important;
        padding: 4rem !important;
        border: 1px solid rgba(148, 163, 184, 0.15) !important;
        box-shadow: 0 40px 100px -20px rgba(0, 0, 0, 0.8) !important;
        width: 100% !important;
        max-width: 500px !important;
        margin: auto !important;
    }

    /* HEADER & LOGO */
    .header-branding {
        text-align: center;
        margin-bottom: 2.5rem;
    }
    .logo-shield {
        font-size: 3.5rem;
        color: #f59e0b; /* Amber Gold */
        text-shadow: 0 0 20px rgba(245, 158, 11, 0.3);
        margin-bottom: 1.2rem;
        display: block;
    }
    .brand-h1 {
        color: #ffffff !important;
        font-size: 2.2rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.04em;
        text-shadow: 0 4px 6px rgba(0,0,0,0.5);
    }
    .brand-h4 {
        color: #ffffff !important;
        font-size: 0.8rem;
        font-weight: 600;
        letter-spacing: 0.15em;
        opacity: 0.8;
        margin-top: 0.4rem;
        text-transform: uppercase;
    }

    /* BRANDING ANCHOR (DNA ICON) - Moved above Tabs */
    .identity-anchor {
        display: flex;
        justify-content: center;
        margin-bottom: 2rem;
    }
    .anchor-circle {
        width: 86px;
        height: 86px;
        border-radius: 50%;
        background: rgba(15, 23, 42, 0.9);
        border: 2px solid #f59e0b;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 2.8rem;
        color: white;
        text-shadow: 0 0 15px #f59e0b;
        box-shadow: 0 0 30px rgba(245, 158, 11, 0.15), inset 0 0 15px rgba(245, 158, 11, 0.1);
        animation: anchor-glow 3s infinite alternate;
    }
    @keyframes anchor-glow {
        from { box-shadow: 0 0 20px rgba(245, 158, 11, 0.2); }
        to { box-shadow: 0 0 40px rgba(245, 158, 11, 0.4); }
    }

    /* TABS */
    div[data-baseweb="tab-list"] { 
        background: rgba(2, 6, 23, 0.8) !important; 
        padding: 5px !important; 
        border-radius: 12px !important; 
        border-bottom: none !important; 
        margin-bottom: 2rem !important; 
    }
    button[data-baseweb="tab"] { color: #94a3b8 !important; font-weight: 700 !important; border-radius: 10px !important; flex: 1 !important; }
    button[aria-selected="true"] { background: #1e3a8a !important; color: #ffffff !important; }

    /* INPUTS */
    div[data-testid="stTextInput"] label { color: #94a3b8 !important; font-size: 0.8rem !important; font-weight: 700 !important; margin-bottom: 0.5rem !important; }
    div[data-testid="stTextInput"] input { 
        background: rgba(15, 23, 42, 0.6) !important; 
        border: 1px solid rgba(148, 163, 184, 0.1) !important; 
        border-radius: 12px !important; 
        color: white !important; 
        padding: 12px 14px !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    div[data-testid="stTextInput"] input:focus { 
        border-color: #f59e0b !important; 
        box-shadow: 0 0 15px rgba(245, 158, 11, 0.2) !important;
        background: rgba(15, 23, 42, 0.9) !important;
    }

    /* SAPPHIRE BLUE BUTTON */
    div.stButton > button { 
        background: linear-gradient(135deg, #1e3a8a 0%, #172554 100%) !important; 
        color: #ffffff !important; 
        border-radius: 14px !important; 
        font-weight: 800 !important; 
        letter-spacing: 0.1rem !important;
        border: none !important; 
        padding: 1rem !important;
        transition: all 0.4s ease !important;
        margin-top: 1rem !important;
    }
    div.stButton > button:hover { 
        box-shadow: 0 0 35px rgba(30, 58, 138, 0.6) !important; 
        transform: translateY(-2px);
    }
</style>
""", unsafe_allow_html=True)

    # 2. MARKER & HEADER
    st.markdown('<div class="auth-anchor"></div>', unsafe_allow_html=True)
    
    # 3. HEADER AREA (Amber Gold Shield)
    st.markdown("""
    <div class="header-branding">
        <i class="lucide-shield-check logo-shield"></i>
        <h1 class="brand-h1">DAT PORTAL</h1>
        <h4 class="brand-h4">Secure Management System</h4>
    </div>
    """, unsafe_allow_html=True)

    # 4. INITIAL AVATAR (Moved above tabs, below header)
    # We'll use a dynamic initial based on the 'Họ và Tên' field if in register mode
    # But since tabs are inside the card, we render the avatar first.
    
    avatar_spot = st.empty()
    
    # Routing Tabs
    tabs = st.tabs(["🔒 ĐĂNG NHẬP", "📝 ĐĂNG KÝ"])
    
    with tabs[0]:
        # Reset avatar spot for login
        avatar_spot.markdown('<div class="identity-anchor"><div class="anchor-circle">🔑</div></div>', unsafe_allow_html=True)
        
        u = st.text_input("🆔 ID TÀI KHOẢN", key="u_login_final", placeholder="Username...")
        p = st.text_input("🔒 MẬT KHẨU", type="password", key="p_login_final", placeholder="Security Key...")
        
        st.write("") # Spacing
        if st.button("KÍCH HOẠT HỆ THỐNG", use_container_width=True, key="btn_login_exec"):
            with st.spinner("🔒 Đang kích hoạt giao thức bảo mật..."):
                res = db_supabase.authenticate(u, p, device_id, ip=ip)
                if res['status'] == 'ok':
                    st.session_state.authenticated = True
                    st.session_state.user = res['user']
                    st.session_state.role = res['role']
                    st.rerun()
                elif res['status'] == 'conflict':
                    st.markdown(f"""
                    <div style="background: rgba(239, 68, 68, 0.15); border: 1px solid #ef4444; border-radius: 12px; padding: 1.5rem; margin-top: 1rem;">
                        <div style="display: flex; align-items: center; margin-bottom: 0.5rem;">
                            <i class="lucide-alert-triangle" style="color: #ef4444; font-size: 1.5rem; margin-right: 0.75rem;"></i>
                            <h4 style="color: #ffffff; margin: 0; font-size: 1rem;">CẢNH BÁO BẢO MẬT</h4>
                        </div>
                        <p style="color: #cbd5e1; font-size: 0.85rem; margin: 0; line-height: 1.5;">
                            {res['message']}
                        </p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.error(res['message'])
        
        st.markdown(f'<div style="text-align:center; margin-top:2.5rem; opacity:0.25;"><code style="font-size:0.6rem; color:#f59e0b;">{device_id[:32]}</code></div>', unsafe_allow_html=True)

    with tabs[1]:
        # 5. VERTICAL SEAMLESS FORM
        reg_fullname = st.text_input("👤 HỌ VÀ TÊN", key="reg_fullname_final", placeholder="Nguyễn Văn A")
        
        # Update Avatar Dynamic Initial
        initial = "🧬"
        if reg_fullname.strip():
            initial = reg_fullname.strip()[0].upper()
        avatar_spot.markdown(f'<div class="identity-anchor"><div class="anchor-circle">{initial}</div></div>', unsafe_allow_html=True)
        
        reg_username = st.text_input("🆔 TÊN ĐĂNG NHẬP", key="reg_u_final", placeholder="Dùng để đăng nhập")
        
        # Grid for CCCD and Phone (Side-by-Side)
        col_c, col_p = st.columns(2)
        with col_c:
            cccd = st.text_input("💳 SỐ CCCD", key="reg_cccd_final", placeholder="092...")
        with col_p:
            phone = st.text_input("📞 ĐIỆN THOẠI", key="reg_phone_final", placeholder="090...")
            
        reg_password = st.text_input("🔒 MẬT KHẨU", type="password", key="reg_p_final")
        reg_confirm = st.text_input("🛡️ XÁC NHẬN MẬT KHẨU", type="password", key="reg_confirm_final")
        
        if st.button("KHỞI TẠO HỒ SƠ", use_container_width=True, key="btn_reg_exec"):
            if not reg_username or not reg_password:
                st.error("⚠️ Vui lòng điền đủ thông tin!")
            elif reg_password != reg_confirm:
                st.error("❌ Mật khẩu xác nhận không khớp!")
            else:
                with st.spinner("🪐 Đang thiết lập hồ sơ trung tâm..."):
                    ok, msg = db_supabase.create_user(
                        reg_username, reg_password, 
                        cccd=cccd, full_name=reg_fullname, phone=phone
                    )
                    if ok:
                        st.success("🛰️ Gửi yêu cầu thành công!")
                    else:
                        st.error(msg)
