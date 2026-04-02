"""
Tra cứu DAT HV - Simplified Modern UI
White toolbar, large fonts, student images
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import json
import time
import sys
import os
import requests
import base64
from io import BytesIO
from PIL import Image

# Thêm parent directory vào path để import các module chung
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if parent_dir not in sys.path:
    sys.path.insert(0, parent_dir)

from dat_utils import DatScraper
from selenium_image_fetcher import display_student_image_selenium, get_student_image_selenium, get_student_data_selenium, get_course_selenium, get_courses_selenium

# Import new user management modules
try:
    from db_utils import (
        create_user, authenticate_user, approve_user, reject_user,
        get_pending_users, get_active_users, update_user, delete_user,
        check_device, register_device, send_notification
    )
    from session_manager import (
        session_monitor, extend_session, set_remember_me_cookie,
        check_remember_me, clear_remember_me, get_device_id,
        handle_device_check, register_user_device
    )
    USER_MANAGEMENT_AVAILABLE = True
except ImportError:
    USER_MANAGEMENT_AVAILABLE = False
    print("Warning: User management modules not available")

# ============================================
# CẤU HÌNH TÀI KHOẢN ĐĂNG NHẬP
# ============================================
DAT_LOGIN_USERS = {
    "admin": "admin123",
    "dat_user": "dat2024",
    "tra_cuu": "dat123"
}

# ============================================
# DESIGN SYSTEM - WHITE TOOLBAR, LARGE FONTS
# ============================================
CSS_STYLES = """
<style>
/* ===== CSS VARIABLES - WHITE THEME ===== */
:root {
    --bg-primary: #f8fafc;
    --bg-secondary: #ffffff;
    --bg-card: #f1f5f9;
    --text-primary: #0f172a;
    --text-secondary: #475569;
    --text-muted: #64748b;
    --accent-primary: #2563eb;
    --accent-secondary: #3b82f6;
    --border-radius: 12px;
    --border-radius-lg: 16px;
    --shadow-sm: 0 1px 2px 0 rgba(0, 0, 0, 0.1);
    --shadow-md: 0 4px 6px -1px rgba(0, 0, 0, 0.15), 0 2px 4px -1px rgba(0, 0, 0, 0.1);
    --shadow-lg: 0 10px 15px -3px rgba(0, 0, 0, 0.2), 0 4px 6px -2px rgba(0, 0, 0, 0.1);
}

/* ===== GLOBAL RESET ===== */
* { box-sizing: border-box; }

/* ===== MAIN CONTAINER - MAX WIDTH ===== */
.main .block-container {
    max-width: 1400px !important;
    padding: 1.5rem !important;
    background: var(--bg-primary) !important;
}

#MainMenu, footer, header {visibility: hidden;}

/* Ẩn nút Rerun/Đào tạo lại ở góc dưới phải */
[data-testid="stStatusWidget"],
[data-testid="stToolbar"],
.st-emotion-cache-zq5wmm,
.st-emotion-cache-1p26h1n,
.css-1pd8x40 {
    display: none !important;
    visibility: hidden !important;
}

/* ===== TYPOGRAPHY - LARGE FONTS ===== */
h1 {
    color: var(--text-primary) !important;
    font-size: 2.5rem !important;
    font-weight: 700 !important;
    margin-bottom: 0.5rem !important;
}

h2 {
    color: var(--text-primary) !important;
    font-size: 2rem !important;
    font-weight: 600 !important;
    margin-bottom: 1rem !important;
}

h3 {
    color: var(--text-secondary) !important;
    font-size: 1.5rem !important;
    font-weight: 600 !important;
    margin-bottom: 0.75rem !important;
}

p, span, div {
    font-size: 1.1rem !important;
}

/* ===== APP HEADER - WHITE ===== */
.app-header {
    background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
    border-radius: var(--border-radius-lg);
    padding: 2rem;
    margin-bottom: 2rem;
    border: 2px solid #e2e8f0;
    box-shadow: var(--shadow-lg);
}

.app-title {
    font-size: 2.5rem;
    font-weight: 700;
    background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.app-subtitle {
    color: var(--text-secondary);
    font-size: 1.25rem;
    margin-top: 0.5rem;
}

.user-info {
    text-align: right;
}

.user-name {
    font-size: 1.25rem;
    font-weight: 600;
    color: var(--text-primary);
}

.user-status {
    font-size: 1rem;
    color: #10b981;
}

/* ===== SEARCH TOOLBAR - WHITE BACKGROUND, LARGE ===== */
.search-toolbar {
    background: #ffffff;
    border-radius: var(--border-radius-lg);
    padding: 2rem;
    margin-bottom: 2rem;
    border: 3px solid #e2e8f0;
    box-shadow: var(--shadow-lg);
}

.search-toolbar-title {
    font-size: 1.75rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 1.5rem;
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

/* ===== FORM INPUTS - LARGE ===== */
.stTextInput > div > div > input {
    background: #ffffff !important;
    border: 2px solid #cbd5e1 !important;
    border-radius: var(--border-radius) !important;
    color: var(--text-primary) !important;
    padding: 1.25rem 1.5rem !important;
    font-size: 1.25rem !important;
    font-weight: 500 !important;
    height: 60px !important;
}

.stTextInput > div > div > input:focus {
    border-color: var(--accent-primary) !important;
    box-shadow: 0 0 0 4px rgba(37, 99, 235, 0.2) !important;
}

.stTextInput label {
    font-size: 1.125rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
    margin-bottom: 0.75rem !important;
}

/* Selectbox - Large */
.stSelectbox > div > div {
    background: #ffffff !important;
    border: 2px solid #cbd5e1 !important;
    border-radius: var(--border-radius) !important;
    color: var(--text-primary) !important;
    font-size: 1.125rem !important;
    height: 60px !important;
}

.stSelectbox label {
    font-size: 1.125rem !important;
    font-weight: 600 !important;
    color: var(--text-primary) !important;
}

/* ===== BUTTONS - WHITE THEME ===== */
.stButton > button {
    background: #ffffff !important;
    color: var(--text-primary) !important;
    border: 2px solid #cbd5e1 !important;
    border-radius: var(--border-radius) !important;
    padding: 1rem 2rem !important;
    font-weight: 600 !important;
    font-size: 1.125rem !important;
    transition: all 0.2s ease !important;
    box-shadow: var(--shadow-sm) !important;
}

.stButton > button:hover {
    background: #f8fafc !important;
    border-color: var(--accent-primary) !important;
    transform: translateY(-2px) !important;
    box-shadow: var(--shadow-md) !important;
}

/* Primary Button - Blue */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%) !important;
    color: white !important;
    border: none !important;
}

.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #1d4ed8 0%, #2563eb 100%) !important;
    box-shadow: 0 4px 12px rgba(37, 99, 235, 0.4) !important;
}

/* ===== RESULTS CARD ===== */
.result-card {
    background: #ffffff;
    border-radius: var(--border-radius-lg);
    padding: 2rem;
    margin-bottom: 1.5rem;
    border: 2px solid #e2e8f0;
    box-shadow: var(--shadow-md);
}

.result-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1.5rem;
    padding-bottom: 1rem;
    border-bottom: 2px solid #e2e8f0;
}

.result-title {
    font-size: 1.5rem;
    font-weight: 700;
    color: var(--text-primary);
}

/* ===== STUDENT IMAGE ===== */
.student-image-container {
    display: flex;
    justify-content: center;
    margin: 1.5rem 0;
}

.student-image {
    width: 200px;
    height: 250px;
    object-fit: cover;
    border-radius: var(--border-radius);
    border: 4px solid #e2e8f0;
    box-shadow: var(--shadow-md);
}

/* ===== DATA TABLE - LARGE FONTS ===== */
.stDataFrame {
    background: #ffffff !important;
    border-radius: var(--border-radius) !important;
    font-size: 1.1rem !important;
}

.stDataFrame th {
    background: #f1f5f9 !important;
    color: var(--text-primary) !important;
    font-weight: 700 !important;
    font-size: 1.1rem !important;
    padding: 1rem !important;
}

.stDataFrame td {
    color: var(--text-secondary) !important;
    font-size: 1.1rem !important;
    padding: 1rem !important;
}

/* ===== SIDEBAR - WHITE ===== */
[data-testid="stSidebar"] {
    background: #ffffff !important;
    border-right: 2px solid #e2e8f0 !important;
}

.sidebar-header {
    background: linear-gradient(135deg, #2563eb 0%, #3b82f6 100%);
    padding: 1.5rem;
    border-radius: var(--border-radius);
    margin-bottom: 1.5rem;
    text-align: center;
}

.sidebar-title {
    color: white !important;
    font-size: 1.25rem !important;
    font-weight: 700 !important;
    margin: 0 !important;
}

.sidebar-item {
    padding: 1rem;
    margin-bottom: 0.5rem;
    border-radius: var(--border-radius);
    font-size: 1.1rem;
    color: var(--text-secondary);
}

/* ===== LOGIN CARD ===== */
.login-card {
    max-width: 480px;
    margin: 3rem auto;
    background: #ffffff;
    border-radius: var(--border-radius-lg);
    padding: 3rem;
    border: 3px solid #e2e8f0;
    box-shadow: var(--shadow-lg);
    text-align: center;
}

.login-icon {
    font-size: 4rem;
    margin-bottom: 1rem;
}

.login-title {
    font-size: 2rem;
    font-weight: 700;
    color: var(--text-primary);
    margin-bottom: 0.5rem;
}

.login-subtitle {
    font-size: 1.125rem;
    color: var(--text-muted);
    margin-bottom: 2rem;
}

/* ===== STATUS BADGES ===== */
.badge {
    display: inline-flex;
    align-items: center;
    padding: 0.5rem 1rem;
    border-radius: 9999px;
    font-size: 1rem;
    font-weight: 600;
}

.badge-success {
    background: #dcfce7;
    color: #166534;
}

.badge-warning {
    background: #fef3c7;
    color: #92400e;
}

/* ===== ALERTS ===== */
.stAlert {
    font-size: 1.125rem !important;
    border-radius: var(--border-radius) !important;
}

/* ===== SPINNER ===== */
.stSpinner > div {
    border-color: var(--accent-primary) !important;
}

/* Mobile responsive */
@media (max-width: 768px) {
    .main .block-container {
        padding: 1rem !important;
    }
    
    h1 { font-size: 1.75rem !important; }
    h2 { font-size: 1.5rem !important; }
    
    .app-title { font-size: 1.75rem; }
    .search-toolbar { padding: 1.5rem; }
    .search-toolbar-title { font-size: 1.25rem; }
}
</style>
"""

# ============================================
# SESSION STATE
# ============================================
def init_dat_session_state():
    """Initialize session state for DAT page"""
    defaults = {
        'dat_logged_in': False,
        'dat_current_user': None,
        'dat_courses': load_courses_cache(),
        'dat_scraper': None,
        'dat_search_results': [],
        'dat_website_logged_in': False,
        'auto_login_attempted': False
    }
    
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value

def load_courses_cache():
    """Load courses from cache file"""
    cache_file = os.path.join(parent_dir, 'courses.json')
    default_courses = {"ALL": "Tất cả các khóa"}
    try:
        if os.path.exists(cache_file):
            with open(cache_file, 'r', encoding='utf-8') as f:
                cached = json.load(f)
                if cached:
                    default_courses.update(cached)
    except:
        pass
    return default_courses

def save_courses_cache(courses):
    """Save courses to cache file"""
    cache_file = os.path.join(parent_dir, 'courses.json')
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump(courses, f, ensure_ascii=False, indent=2)
    except:
        pass

# ============================================
# AUTO LOGIN
# ============================================
def auto_login_dat_website():
    """Auto login to DAT Website"""
    if st.session_state.dat_website_logged_in:
        return True
    
    try:
        if not st.session_state.dat_scraper:
            st.session_state.dat_scraper = DatScraper()
        
        scraper = st.session_state.dat_scraper
        success, msg = scraper.login()
        
        if success:
            st.session_state.dat_website_logged_in = True
            courses = scraper.get_courses()
            if courses:
                st.session_state.dat_courses.update(courses)
                save_courses_cache(courses)
            return True
        else:
            st.session_state.dat_website_logged_in = False
            return False
    except Exception as e:
        st.session_state.dat_website_logged_in = False
        return False

# ============================================
# HELPER FUNCTIONS
# ============================================
# ============================================
# CACHED HELPERS
# ============================================
@st.cache_data(ttl=300)  # Cache 5 minutes
def get_course_with_cache(cccd: str, course_id: str = "ALL") -> str:
    """Fetch course using Selenium with caching."""
    if not cccd:
        return ""
    return get_course_selenium(cccd, course_id, "92005", "@92005@")


@st.cache_data(ttl=300)  # Cache 5 minutes
def get_courses_with_cache() -> dict:
    """Fetch course list using Selenium with caching."""
    courses_list = get_courses_selenium("92005", "@92005@")
    if courses_list:
        return {c['id']: c['name'] for c in courses_list if c['id'] and c['name']}
    return {}


# ============================================
# TRAINING REQUIREMENTS BY LICENSE CLASS
# ============================================
# Theo quy định của Tổng cục Đường bộ Việt Nam
DEFAULT_THRESHOLDS = {
    'B': {'km': 810, 'gio': 20, 'dem': 4},       # Hạng B: 810km, 20h, 4h đêm
    'B1': {'km': 810, 'gio': 20, 'dem': 4},      # Hạng B1/B01: 810km, 20h, 4h đêm
    'B01': {'km': 810, 'gio': 20, 'dem': 4},     # Hạng B01: 810km, 20h, 4h đêm
    'C': {'km': 810, 'gio': 20, 'dem': 4},       # Hạng C: 810km, 20h, 4h đêm
    'C1': {'km': 810, 'gio': 20, 'dem': 4},      # Hạng C1: 810km, 20h, 4h đêm
    'D': {'km': 810, 'gio': 20, 'dem': 4},       # Hạng D: 810km, 20h, 4h đêm
    'E': {'km': 810, 'gio': 20, 'dem': 4},       # Hạng E: 810km, 20h, 4h đêm
    'F': {'km': 810, 'gio': 20, 'dem': 4},       # Hạng F: 810km, 20h, 4h đêm
    'DEFAULT': {'km': 810, 'gio': 20, 'dem': 4}  # Mặc định: 810km, 20h, 4h đêm
}


def extract_license_class(course_name: str) -> str:
    """Extract license class (B, B1, B01, C1, etc.) from course name."""
    if not course_name:
        return 'DEFAULT'
    
    course_upper = course_name.upper()
    
    # Check for specific patterns
    if 'B01' in course_upper or 'B1' in course_upper:
        return 'B1'
    if 'C1' in course_upper:
        return 'C1'
    if 'C' in course_upper and 'C1' not in course_upper:
        return 'C'
    if 'B' in course_upper and 'B1' not in course_upper and 'B01' not in course_upper:
        return 'B'
    if 'D' in course_upper:
        return 'D'
    if 'E' in course_upper:
        return 'E'
    if 'F' in course_upper:
        return 'F'
    
    return 'DEFAULT'


def get_training_requirements(course_name: str) -> dict:
    """
    Get training requirements (km, gio, dem) for a license class.
    Priority: 1. Try to fetch from DAT website, 2. Use default values.
    """
    license_class = extract_license_class(course_name)
    
    # Try to get from DAT website (through scraper session if available)
    # This is a placeholder for future implementation
    # For now, use default values based on license class
    
    return DEFAULT_THRESHOLDS.get(license_class, DEFAULT_THRESHOLDS['DEFAULT'])


def get_student_image_url(ma_hv):
    """Generate student image URL from ma_hv"""
    if not ma_hv:
        return None
    base_url = "http://dat.taydo.store:55"
    # Format: 92005-xxxxxxxxxxxxxxxxx -> extract the second part
    parts = ma_hv.split('-')
    if len(parts) >= 2:
        student_id = parts[1]
        return f"{base_url}/anh/hocvien/{student_id}.jpg"
    # Try other formats
    if ma_hv.isdigit():
        return f"{base_url}/anh/hocvien/{ma_hv}.jpg"
    return None

def display_student_image(image_url, scraper=None, ma_hv=None, base64_data=None, img_html=None, student=None):
    """Display student image from URL, base64, or HTML"""
    
    # Try base64 first
    if base64_data and isinstance(base64_data, str) and base64_data.startswith('data:image'):
        try:
            parts = base64_data.split(',')
            if len(parts) == 2:
                img_bytes = base64.b64decode(parts[1])
                image = Image.open(BytesIO(img_bytes))
                st.image(image, width=200, caption=f"📷 Ảnh HV")
                return True
        except Exception as e:
            pass
    
    # Try HTML img tag with base64
    if img_html and isinstance(img_html, str):
        try:
            # Extract src from img tag
            import re
            src_match = re.search(r'src=["\']([^"\']+)["\']', img_html)
            if src_match:
                src_value = src_match.group(1)
                if src_value.startswith('data:image'):
                    parts = src_value.split(',')
                    if len(parts) == 2:
                        img_bytes = base64.b64decode(parts[1])
                        image = Image.open(BytesIO(img_bytes))
                        st.image(image, width=200, caption=f"📷 Ảnh HV")
                        return True
        except Exception as e:
            pass
    
    # Try URL if no base64
    if not ma_hv:
        st.warning("⚠️ Không có Mã HV")
        return False
    
    # Extract student ID
    parts = ma_hv.split('-')
    if len(parts) < 2:
        st.warning(f"⚠️ Mã HV không đúng định dạng: {ma_hv}")
        return False
    
    student_id = parts[1]
    base_url = "http://dat.taydo.store:55"
    
    # Try multiple URL patterns
    urls_to_try = [
        f"{base_url}/anh/hocvien/{student_id}.jpg",
        f"{base_url}/anh/hocvien/{student_id}.JPG",
    ]
    
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Referer": f"{base_url}/tim-kiem-hv-ct.php",
        "Accept": "image/avif,image/webp,image/apng,image/svg+xml,image/*,*/*;q=0.8"
    }
    
    for img_url in urls_to_try:
        try:
            if scraper and hasattr(scraper, 'session') and scraper.session:
                response = scraper.session.get(img_url, headers=headers, timeout=10)
            else:
                response = requests.get(img_url, headers=headers, timeout=10)
            
            if response.status_code == 200 and len(response.content) > 1000:
                try:
                    image = Image.open(BytesIO(response.content))
                    st.image(image, width=200, caption=f"📷 Ảnh HV: {student_id}")
                    return True
                except:
                    continue
        except:
            continue
    
    # SELENIUM FALLBACK: Try using Selenium to fetch image from browser
    try:
        cccd = student.get('CCCD', '') if 'student' in locals() else None
        if cccd:
            with st.spinner("🔄 Đang tải ảnh từ trình duyệt..."):
                image_data = get_student_image_selenium(cccd, "ALL", "92005", "@92005@")
            if image_data:
                if isinstance(image_data, str) and image_data.startswith('data:image'):
                    st.image(image_data, width=200, caption=f"📷 Ảnh HV (Selenium)")
                    return True
                elif isinstance(image_data, bytes):
                    st.image(image_data, width=200, caption=f"📷 Ảnh HV (Selenium)")
                    return True
    except Exception as e:
        pass  # Silently fail, show fallback below
    
    st.info(f"📷 Không có ảnh cho HV: {student_id}")
    return False

# ============================================
# LOGIN & REGISTRATION PAGE
# ============================================
def show_login_page():
    """Modern login page with registration"""
    st.markdown(CSS_STYLES, unsafe_allow_html=True)
    
    # Check remember me first
    if USER_MANAGEMENT_AVAILABLE:
        remembered_user = check_remember_me()
        if remembered_user and remembered_user['status'] == 'active':
            # Auto login with remembered user
            device_id = get_device_id()
            allowed, conflict = handle_device_check(remembered_user['id'], device_id)
            
            if allowed:
                st.session_state.dat_logged_in = True
                st.session_state.dat_current_user = remembered_user['username']
                st.session_state.user_id = remembered_user['id']
                st.session_state.remember_me = True
                register_user_device(remembered_user['id'])
                st.rerun()
            else:
                st.warning("⚠️ Tài khoản đang đăng nhập trên thiết bị khác!")
                send_notification('device_conflict', 
                    f"Phát hiện đăng nhập từ thiết bị khác: {remembered_user['username']}",
                    remembered_user['id'])
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        # Create tabs for Login and Register
        tab_login, tab_register = st.tabs(["🔓 Đăng nhập", "📝 Đăng ký"])
        
        with tab_login:
            st.markdown("""
                <div class="login-card">
                    <div class="login-icon">🔐</div>
                    <div class="login-title">Tra cứu DAT HV</div>
                    <div class="login-subtitle">Hệ thống tra cứu thông tin học viên</div>
                </div>
            """, unsafe_allow_html=True)
            
            with st.form("login_form", clear_on_submit=False):
                username = st.text_input("👤 Tài khoản", placeholder="Nhập tài khoản", key="login_username")
                password = st.text_input("🔑 Mật khẩu", type="password", placeholder="Nhập mật khẩu", key="login_password")
                remember_me = st.checkbox("📝 Ghi nhớ đăng nhập", key="remember_me_checkbox")
                
                submitted = st.form_submit_button("🔓 ĐĂNG NHẬP", use_container_width=True, type="primary")
                
                if submitted:
                    if USER_MANAGEMENT_AVAILABLE:
                        # Use new database authentication
                        success, user = authenticate_user(username, password)
                        
                        if success and user:
                            # Check device
                            device_id = get_device_id()
                            allowed, conflict = handle_device_check(user['id'], device_id)
                            
                            if not allowed:
                                st.error("❌ Tài khoản đang đăng nhập trên thiết bị khác!")
                                send_notification('device_conflict',
                                    f"Phát hiện đăng nhập từ thiết bị khác: {username}",
                                    user['id'])
                                return
                            
                            # Register device
                            register_user_device(user['id'])
                            
                            # Set remember me
                            if remember_me:
                                set_remember_me_cookie(user['id'])
                            
                            st.session_state.dat_logged_in = True
                            st.session_state.dat_current_user = username
                            st.session_state.user_id = user['id']
                            st.session_state.remember_me = remember_me
                            
                            with st.spinner("🔌 Đang kết nối DAT Website..."):
                                auto_success = auto_login_dat_website()
                            
                            if auto_success:
                                st.success("✅ Đã kết nối DAT Website!")
                            else:
                                st.warning("⚠️ Không kết nối được DAT Website")
                            
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            # Fall back to legacy authentication
                            if username in DAT_LOGIN_USERS and DAT_LOGIN_USERS[username] == password:
                                st.session_state.dat_logged_in = True
                                st.session_state.dat_current_user = username
                                
                                with st.spinner("🔌 Đang kết nối DAT Website..."):
                                    auto_success = auto_login_dat_website()
                                
                                if auto_success:
                                    st.success("✅ Đã kết nối DAT Website!")
                                else:
                                    st.warning("⚠️ Không kết nối được DAT Website")
                                
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.error("❌ Tài khoản hoặc mật khẩu không đúng!")
                    else:
                        # Legacy authentication only
                        if username in DAT_LOGIN_USERS and DAT_LOGIN_USERS[username] == password:
                            st.session_state.dat_logged_in = True
                            st.session_state.dat_current_user = username
                            
                            with st.spinner("🔌 Đang kết nối DAT Website..."):
                                auto_success = auto_login_dat_website()
                            
                            if auto_success:
                                st.success("✅ Đã kết nối DAT Website!")
                            else:
                                st.warning("⚠️ Không kết nối được DAT Website")
                            
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.error("❌ Tài khoản hoặc mật khẩu không đúng!")
        
        with tab_register:
            st.markdown("""
                <div class="login-card">
                    <div class="login-icon">📝</div>
                    <div class="login-title">Đăng ký tài khoản</div>
                    <div class="login-subtitle">Tạo tài khoản mới (chờ admin phê duyệt)</div>
                </div>
            """, unsafe_allow_html=True)
            
            if USER_MANAGEMENT_AVAILABLE:
                with st.form("register_form", clear_on_submit=True):
                    reg_username = st.text_input("👤 Tên đăng nhập", placeholder="Nhập username", key="reg_username")
                    reg_password = st.text_input("🔑 Mật khẩu", type="password", placeholder="Nhập mật khẩu", key="reg_password")
                    reg_password_confirm = st.text_input("🔑 Nhập lại mật khẩu", type="password", placeholder="Xác nhận mật khẩu", key="reg_password_confirm")
                    reg_fullname = st.text_input("👤 Họ và tên", placeholder="Nhập họ tên đầy đủ", key="reg_fullname")
                    reg_phone = st.text_input("📱 Số điện thoại", placeholder="Nhập số điện thoại", key="reg_phone")
                    reg_email = st.text_input("📧 Email", placeholder="Nhập email", key="reg_email")
                    
                    submitted_reg = st.form_submit_button("📝 ĐĂNG KÝ", use_container_width=True, type="primary")
                    
                    if submitted_reg:
                        # Validate input
                        if not reg_username or not reg_password or not reg_fullname:
                            st.error("❌ Vui lòng điền đầy đủ thông tin bắt buộc!")
                        elif reg_password != reg_password_confirm:
                            st.error("❌ Mật khẩu không khớp!")
                        elif len(reg_password) < 6:
                            st.error("❌ Mật khẩu phải có ít nhất 6 ký tự!")
                        else:
                            # Create user with pending status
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
                                st.success("✅ Đăng ký thành công! Tài khoản đang chờ admin phê duyệt.")
                                st.info("🔔 Bạn sẽ nhận được thông báo khi tài khoản được kích hoạt.")
                            else:
                                st.error(f"❌ {message}")
            else:
                st.warning("⚠️ Hệ thống đăng ký tạm thời không khả dụng.")
        
        st.markdown("""
            <div style="text-align: center; margin-top: 1.5rem; font-size: 1rem; color: #64748b;">
                <p>🔒 Hệ thống chỉ dành cho người dùng được cấp quyền</p>
                <a href="http://localhost:8501" style="color: #2563eb; text-decoration: none; font-weight: 600;">
                    ← Quay về Trang chủ
                </a>
            </div>
        """, unsafe_allow_html=True)

# ============================================
# MAIN APPLICATION - SIMPLIFIED (ONLY SEARCH)
# ============================================
def show_dat_lookup_page():
    """Simplified DAT lookup page - only search functionality"""
    # Monitor session timeout
    if USER_MANAGEMENT_AVAILABLE:
        session_monitor()
    
    st.markdown(CSS_STYLES, unsafe_allow_html=True)
    
    # App Header
    st.markdown(f"""
        <div class="app-header">
            <div style="display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 1rem;">
                <div>
                    <div class="app-title">📋 Tra cứu DAT HV</div>
                    <div class="app-subtitle">Tra cứu thông tin học viên lái xe</div>
                </div>
                <div class="user-info">
                    <div class="user-name">👤 {st.session_state.dat_current_user}</div>
                    <div class="user-status">🟢 Đã đăng nhập</div>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Sidebar - Simplified
    with st.sidebar:
        st.markdown("""
            <div class="sidebar-header">
                <div class="sidebar-title">🌐 Trạng thái</div>
            </div>
        """, unsafe_allow_html=True)
        
        # Auto login
        if not st.session_state.dat_website_logged_in and not st.session_state.auto_login_attempted:
            st.session_state.auto_login_attempted = True
            with st.spinner("🔌 Đang kết nối..."):
                auto_login_dat_website()
        
        if st.session_state.dat_website_logged_in:
            st.markdown('<div class="badge badge-success">✅ Đã kết nối DAT</div>', unsafe_allow_html=True)
        else:
            st.markdown('<div class="badge badge-warning">⚠️ Chưa kết nối</div>', unsafe_allow_html=True)
            if st.button("🔗 Kết nối lại", type="primary", use_container_width=True):
                st.session_state.auto_login_attempted = False
                st.rerun()
        
        st.markdown("<hr style='margin: 1.5rem 0; border: 1px solid #e2e8f0;'>", unsafe_allow_html=True)
        
        if st.button("🚪 Đăng xuất", type="secondary", use_container_width=True):
            # Clear remember me if exists
            if USER_MANAGEMENT_AVAILABLE and 'user_id' in st.session_state:
                clear_remember_me(st.session_state.user_id)
            
            st.session_state.dat_logged_in = False
            st.session_state.dat_current_user = None
            st.session_state.user_id = None
            st.session_state.dat_scraper = None
            st.session_state.dat_website_logged_in = False
            st.session_state.auto_login_attempted = False
            st.rerun()
    
    # Search Toolbar - WHITE, LARGE
    st.markdown("""
        <div class="search-toolbar">
            <div class="search-toolbar-title">
                🔍 Tra cứu DAT HV
            </div>
    """, unsafe_allow_html=True)
    
    # Large search inputs
    col1, col2, col3 = st.columns([3, 2, 1])
    
    with col1:
        search_query = st.text_input(
            "🔎 Nhập CCCD hoặc Tên học viên",
            placeholder="Ví dụ: 079202000123 hoặc Nguyễn Văn A",
            key="search_query",
            label_visibility="visible"
        )
    
    with col2:
        course_options = ["Tất cả các khóa"] + [f"{v} ({k})" for k, v in st.session_state.dat_courses.items() if k != "ALL"]
        selected = st.selectbox(
            "📚 Chọn khóa học",
            course_options,
            key="search_course",
            label_visibility="visible"
        )
        selected_course = "ALL"
        if selected != "Tất cả các khóa":
            for k, v in st.session_state.dat_courses.items():
                if f"{v} ({k})" == selected:
                    selected_course = k
                    break
    
    with col3:
        st.write("")
        st.write("")
        search_clicked = st.button("🔍 TÌM KIẾM", type="primary", use_container_width=True)
    
    st.markdown("</div>", unsafe_allow_html=True)
    
    # Handle search
    if search_clicked:
        if not search_query.strip():
            st.warning("⚠️ Vui lòng nhập CCCD hoặc Tên học viên!")
        elif not st.session_state.dat_website_logged_in:
            st.error("❌ Chưa kết nối DAT Website! Vui lòng đợi hoặc nhấn 'Kết nối lại'")
        else:
            with st.spinner("🔍 Đang tra cứu thông tin học viên..."):
                results, msg = st.session_state.dat_scraper.search_student(
                    selected_course, 
                    search_query.strip()
                )
                
                # Check if we need Selenium fallback (empty results or missing course data)
                need_selenium = False
                if not results:
                    need_selenium = True
                elif results and (not results[0].get('Mã khoá') or results[0].get('Mã khoá') == ''):
                    need_selenium = True
                
                # Fallback to Selenium for dynamic content
                if need_selenium:
                    with st.spinner("🔄 Đang tải dữ liệu từ trình duyệt (Selenium)..."):
                        selenium_results = get_student_data_selenium(
                            search_query.strip(),
                            selected_course,
                            "92005",
                            "@92005@"
                        )
                        if selenium_results:
                            results = selenium_results
                            msg = "Success (Selenium)"
                
                if results:
                    st.session_state.dat_search_results = results
                    st.success(f"✅ Tìm thấy {len(results)} học viên!")
                else:
                    st.warning(f"⚠️ Không tìm thấy học viên: {msg}")
    
    # Display Results with Images
    if st.session_state.dat_search_results:
        st.markdown(f"""
            <div class="result-card">
                <div class="result-header">
                    <span class="result-title">📋 Kết quả tra cứu ({len(st.session_state.dat_search_results)} học viên)</span>
                </div>
        """, unsafe_allow_html=True)
        
        for idx, student in enumerate(st.session_state.dat_search_results):
            with st.container():
                # Header with name
                st.markdown(f"""
                    <div style="background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%); border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; border: 2px solid #cbd5e1;">
                        <h3 style="margin: 0; font-size: 1.75rem; color: #0f172a; font-weight: 700;">
                            👤 {student.get('Họ và tên', 'Không rõ')}
                        </h3>
                    </div>
                """, unsafe_allow_html=True)
                
                # Layout: Image + Info
                col_img, col_info = st.columns([1, 4])
                
                with col_img:
                    # Display student image
                    image_url = student.get('Hình ảnh', '')
                    base64_data = student.get('Hình ảnh_base64', '')
                    img_html = student.get('Hình ảnh_HTML', '')
                    ma_hv = student.get('Mã học viên', '')
                    
                    # Try to display image
                    display_student_image(
                        image_url if image_url else None, 
                        st.session_state.get('dat_scraper'),
                        ma_hv,
                        base64_data,
                        img_html,
                        student
                    )
                
                with col_info:
                    # Row 1: Basic Info
                    # Fetch course from Selenium if missing
                    course_display = student.get('Mã khoá', '')
                    cccd = student.get('CCCD', '')
                    
                    if not course_display or course_display == 'N/A':
                        if cccd:
                            # Bypass cache for testing
                            course_display = get_course_selenium(cccd, "ALL", "92005", "@92005@")
                    
                    # Ensure we have a value to display
                    if not course_display:
                        course_display = 'N/A'
                    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">🆔 CCCD</div>
                                <div style="font-size: 1.35rem; color: #0f172a; font-weight: 700;">{student.get('CCCD', 'N/A')}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">📅 Ngày sinh</div>
                                <div style="font-size: 1.35rem; color: #0f172a; font-weight: 700;">{student.get('Ngày sinh', 'N/A')}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with c3:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; margin-bottom: 0.5rem;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">📚 Khóa học</div>
                                <div style="font-size: 1.2rem; color: #0f172a; font-weight: 700;">{course_display[:30]}{'...' if len(str(course_display)) > 30 else ''}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Row 2: Training Stats with Đủ/Thiếu check
                    c4, c5, c6, c7 = st.columns(4)
                    
                    # Helper function to parse values
                    def parse_value(value, default=0):
                        try:
                            if isinstance(value, (int, float)):
                                return float(value)
                            if value and str(value).strip():
                                return float(str(value).replace(',', '').replace(' ', ''))
                            return default
                        except:
                            return default
                    
                    # Get training requirements based on license class
                    course_name = course_display if course_display else ''
                    THRESHOLDS = get_training_requirements(course_name)
                    
                    # Tổng km
                    km_val = parse_value(student.get('Tổng km', 0))
                    km_display = student.get('Tổng km', '0')
                    if km_val >= THRESHOLDS['km']:
                        km_text = f"{km_display}(Đủ)"
                        km_color = '#166534'
                    else:
                        km_missing = THRESHOLDS['km'] - km_val
                        km_text = f"{km_display}(Còn {km_missing:.1f})"
                        km_color = '#dc2626'
                    
                    with c4:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; text-align: center;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">📏 Tổng km</div>
                                <div style="font-size: 1.5rem; color: {km_color}; font-weight: 800;">{km_text}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Tổng giờ
                    gio_val = parse_value(student.get('Tổng giờ', 0))
                    gio_display = student.get('Tổng giờ', '0')
                    if gio_val >= THRESHOLDS['gio']:
                        gio_text = f"{gio_display}(Đủ)"
                        gio_color = '#166534'
                    else:
                        gio_missing = THRESHOLDS['gio'] - gio_val
                        # Format missing hours like "1h46" or "0.5"
                        gio_missing_hours = int(gio_missing)
                        gio_missing_mins = int((gio_missing - gio_missing_hours) * 60)
                        if gio_missing_hours > 0 and gio_missing_mins > 0:
                            gio_missing_str = f"{gio_missing_hours}h{gio_missing_mins:02d}"
                        elif gio_missing_hours > 0:
                            gio_missing_str = f"{gio_missing_hours}h"
                        else:
                            gio_missing_str = f"{gio_missing_mins}p"
                        gio_text = f"{gio_display}(Còn {gio_missing_str})"
                        gio_color = '#dc2626'
                    
                    with c5:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; text-align: center;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">⏱️ Tổng giờ</div>
                                <div style="font-size: 1.5rem; color: {gio_color}; font-weight: 800;">{gio_text}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Giờ đêm
                    dem_val = parse_value(student.get('Đêm', 0))
                    dem_display = student.get('Đêm', '0')
                    if dem_val >= THRESHOLDS['dem']:
                        dem_text = f"{dem_display}(Đủ)"
                        dem_color = '#166534'
                    else:
                        dem_missing = THRESHOLDS['dem'] - dem_val
                        dem_missing_hours = int(dem_missing)
                        dem_missing_mins = int((dem_missing - dem_missing_hours) * 60)
                        if dem_missing_hours > 0 and dem_missing_mins > 0:
                            dem_missing_str = f"{dem_missing_hours}h{dem_missing_mins:02d}"
                        elif dem_missing_hours > 0:
                            dem_missing_str = f"{dem_missing_hours}h"
                        else:
                            dem_missing_str = f"{dem_missing_mins}p"
                        dem_text = f"{dem_display}(Còn {dem_missing_str})"
                        dem_color = '#dc2626'
                    
                    with c6:
                        st.markdown(f"""
                            <div style="background: #f8fafc; padding: 1rem; border-radius: 8px; text-align: center;">
                                <div style="font-size: 1rem; color: #64748b; margin-bottom: 0.25rem;">🌙 Giờ đêm</div>
                                <div style="font-size: 1.5rem; color: {dem_color}; font-weight: 800;">{dem_text}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Giờ STĐ (giữ nguyên)
                    std_value = student.get('STĐ', '0')
                    std_color = '#166534' if std_value and str(std_value) not in ['0', ''] else '#dc2626'
                    std_bg = '#dcfce7' if std_value and str(std_value) not in ['0', ''] else '#fee2e2'
                    with c7:
                        st.markdown(f"""
                            <div style="background: {std_bg}; padding: 1rem; border-radius: 8px; text-align: center;">
                                <div style="font-size: 1rem; color: {std_color}; margin-bottom: 0.25rem;">🚗 Giờ STĐ</div>
                                <div style="font-size: 1.5rem; color: {std_color}; font-weight: 800;">{std_value if std_value else '0'}</div>
                            </div>
                        """, unsafe_allow_html=True)
                
                st.markdown("<hr style='margin: 1.5rem 0; border: 2px solid #e2e8f0;'>", unsafe_allow_html=True)
        
        st.markdown("</div>", unsafe_allow_html=True)
    
    # No results message
    elif not st.session_state.dat_search_results and not search_clicked:
        st.markdown("""
            <div style="text-align: center; padding: 4rem; color: #64748b;">
                <div style="font-size: 4rem; margin-bottom: 1rem;">🔍</div>
                <div style="font-size: 1.5rem; font-weight: 600; margin-bottom: 0.5rem;">Nhập thông tin để tra cứu</div>
                <div style="font-size: 1.25rem;">Nhập CCCD hoặc Tên học viên và nhấn TÌM KIẾM</div>
            </div>
        """, unsafe_allow_html=True)

# ============================================
# MAIN
# ============================================
st.set_page_config(
    page_title="Tra cứu DAT HV",
    page_icon="🔐",
    layout="wide",
    initial_sidebar_state="collapsed" if not st.session_state.get('dat_logged_in') else "expanded"
)

init_dat_session_state()

if not st.session_state.dat_logged_in:
    show_login_page()
else:
    show_dat_lookup_page()
