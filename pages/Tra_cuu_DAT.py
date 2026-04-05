"""
Tra cứu DAT HV - Simplified Modern UI
White toolbar, large fonts, student images
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import json
import requests
import base64
import time
from io import BytesIO
from PIL import Image
from session_manager import force_logout
import extra_streamlit_components as etc

# Initialize Cookie Manager for Persistent Login
if 'cookie_manager' not in st.session_state:
    st.session_state.cookie_manager = etc.CookieManager()

def check_persistent_login_user():
    """Auto-login using cookies if session is empty"""
    if st.session_state.get('user_id'):
        return
    
    cookies = st.session_state.cookie_manager.get_all()
    token = cookies.get('remember_token')
    
    if token:
        from db_utils import check_remember_token
        user = check_remember_token(token)
        if user:
            st.session_state.user_id = user['id']
            st.session_state.username = user['username']
            st.session_state.user_role = user['role']
            register_user_device(user['id'], get_device_id())
            st.rerun()

# Standard imports are enough when running as a Streamlit page from root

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

if not st.session_state.get('user_id'):
    # Try cookie recovery before switching to login
    check_persistent_login_user()
    
    if not st.session_state.get('user_id'):
        st.warning("⚠️ Vui lòng đăng nhập từ trang chủ trước khi tiếp tục.")
        time.sleep(1.5)
        st.switch_page("app.py")
        st.stop()

# Đồng bộ session từ app.py sang tra cứu
st.session_state.dat_logged_in = True
st.session_state.dat_current_user = st.session_state.get('username', 'Khách')
user_role = st.session_state.get('user_role', 'user')
username = st.session_state.get('username', 'Khách')

# ============================================
# DESIGN SYSTEM - WHITE TOOLBAR, LARGE FONTS
# ============================================
CSS_STYLES = """
<style>
/* ===== CSS VARIABLES - DARK SAAS THEME ===== */
:root {
    --bg-main: #020617;
    --bg-card: #0f172a;
    --border-color: #1e293b;
    --primary-color: #3b82f6;
    --primary-hover: #2563eb;
    --text-main: #e2e8f0;
    --text-muted: #94a3b8;
    --success-bg: rgba(16, 185, 129, 0.1);
    --success-text: #34d399;
    --warning-bg: rgba(245, 158, 11, 0.1);
    --warning-text: #fbbf24;
    --danger-bg: rgba(239, 68, 68, 0.1);
    --danger-text: #f87171;
    --border-radius: 12px;
    --shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.3), 0 2px 4px -1px rgba(0, 0, 0, 0.2);
}

/* ===== GLOBAL RESET & BACKGROUND ===== */
.main .block-container {
    max-width: 1100px !important;
    padding: 1.5rem !important;
    background: var(--bg-main) !important;
}
[data-testid="stAppViewContainer"] {
    background: var(--bg-main) !important;
}

/* HIDE STREAMLIT JUNK */
#MainMenu, footer, header, [data-testid="stStatusWidget"], [data-testid="stToolbar"] {
    display: none !important;
}

/* ===== TYPOGRAPHY ===== */
h1, h2, h3, p, span, div, label {
    color: var(--text-main) !important;
    font-family: 'Inter', system-ui, -apple-system, sans-serif !important;
}

/* ===== CARDS ===== */
.header-card, .search-card, .result-card {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: var(--border-radius);
    padding: 1.5rem;
    box-shadow: var(--shadow);
    margin-bottom: 1.5rem;
}

/* Header specific */
.header-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 1rem;
}
.header-title {
    font-size: 1.75rem;
    font-weight: 700;
    margin: 0;
    background: linear-gradient(to right, #3b82f6, #8b5cf6);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
}
.header-subtitle {
    color: var(--text-muted) !important;
    font-size: 0.95rem;
    margin-top: 0.25rem;
}

/* ===== BADGES ===== */
.badge {
    display: inline-flex;
    align-items: center;
    padding: 0.35rem 0.75rem;
    border-radius: 9999px;
    font-size: 0.85rem;
    font-weight: 600;
}
.badge-success { background: var(--success-bg); color: var(--success-text); border: 1px solid rgba(52, 211, 153, 0.2); }
.badge-warning { background: var(--warning-bg); color: var(--warning-text); border: 1px solid rgba(251, 191, 36, 0.2); }

/* ===== STREAMLIT INPUTS ===== */
.stTextInput > div > div > input, .stSelectbox > div > div {
    background: #020617 !important;
    border: 1px solid #1e293b !important;
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    border-radius: 8px !important;
    padding: 0.75rem 1rem !important;
}
.stTextInput > div > div > input:focus, .stSelectbox > div > div:focus-within {
    border-color: #3b82f6 !important;
    box-shadow: 0 0 0 2px rgba(59, 130, 246, 0.2) !important;
}
.stSelectbox label, .stTextInput label {
    color: #94a3b8 !important;
    font-size: 0.9rem !important;
    font-weight: 500 !important;
    margin-bottom: 0.5rem !important;
}

/* === DOM FUNDAMENTAL SELECTBOX FIX === */
/* Xóa bỏ mọi nền mờ, background ảo, overlay của thẻ input che khuất chữ */
div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background-color: #020617 !important;
    border-color: #1e293b !important;
}

div[data-testid="stSelectbox"] div[data-baseweb="select"] * {
    color: #ffffff !important;
    -webkit-text-fill-color: #ffffff !important;
    opacity: 1 !important;
    text-shadow: none !important;
    mix-blend-mode: normal !important;
}

div[data-testid="stSelectbox"] input {
    background-color: transparent !important; /* KHÔNG để màu nền che khuất chữ */
}

/* Icon dropdown */
div[data-testid="stSelectbox"] svg {
    fill: #ffffff !important;
    color: #ffffff !important;
}

/* Dropdown menu items */
div[data-baseweb="popover"] ul li,
div[role="listbox"] ul li {
    background-color: #0f172a !important;
    color: #ffffff !important;
}

div[data-baseweb="popover"] ul li:hover,
div[role="listbox"] ul li:hover {
    background-color: #1e293b !important;
    color: #60a5fa !important;
}


/* ===== BUTTONS ===== */
.stButton > button {
    border-radius: 8px !important;
    font-weight: 600 !important;
    padding: 0.75rem 1.5rem !important;
    transition: all 0.2s ease !important;
    border: 1px solid var(--border-color) !important;
    background: var(--bg-card) !important;
    color: var(--text-main) !important;
    height: auto !important;
}
.stButton > button[kind="primary"] {
    background: var(--primary-color) !important;
    color: white !important;
    border: none !important;
}
.stButton > button[kind="primary"]:hover {
    background: var(--primary-hover) !important;
}

/* ===== SIDEBAR ===== */
[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border-color) !important;
}
[data-testid="stSidebar"] * {
    color: var(--text-main) !important;
}

/* ===== STUDENT RESULTS HTML ===== */
.student-avatar {
    width: 140px;
    height: 180px;
    object-fit: cover;
    border-radius: 8px;
    border: 2px solid var(--border-color);
}
.info-label {
    color: var(--text-muted);
    font-size: 0.85rem;
    margin-bottom: 0.2rem;
}
.info-val {
    color: var(--text-main);
    font-size: 1.1rem;
    font-weight: 600;
}
.stat-box {
    background: var(--bg-main);
    border: 1px solid var(--border-color);
    border-radius: 8px;
    padding: 1rem;
    text-align: center;
}

/* ===== RESPONSIVE MEDIA QUERIES ===== */
@media (max-width: 768px) {
    .main .block-container {
        padding: 0.75rem !important;
    }
    .header-card, .search-card, .result-card {
        padding: 1rem;
    }
    .header-card {
        flex-direction: column;
        align-items: flex-start;
    }
    .student-wrapper {
        flex-direction: column;
        align-items: center;
        text-align: center;
    }
    /* Magic to make columns stack */
    [data-testid="column"] {
        width: 100% !important;
        flex: 1 1 100% !important;
        min-width: 100% !important;
        margin-bottom: 1rem;
    }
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
    cache_file = 'courses.json'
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
    cache_file = 'courses.json'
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

# ============================================
# MAIN APPLICATION - SIMPLIFIED (ONLY SEARCH)
# ============================================
def show_dat_lookup_page():
    """Simplified DAT lookup page - only search functionality"""
    # Monitor session timeout and device conflict
    if USER_MANAGEMENT_AVAILABLE:
        session_monitor()
    
    st.markdown(CSS_STYLES, unsafe_allow_html=True)
    
    # Sidebar - Consolidated Navigation
    with st.sidebar:
        st.markdown(f"### 👤 {st.session_state.get('username', 'Khách')}")
        st.caption(f"Quyền: {st.session_state.get('user_role', 'user').upper()}")
        
        # Connection Status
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

        st.markdown("---")
        
        # Navigation
        if st.session_state.get('user_role') == 'admin':
            if st.button("⬅️ QUAY LẠI QUẢN TRỊ", use_container_width=True):
                st.switch_page("app.py")
        
        if st.button("🚪 ĐĂNG XUẤT", use_container_width=True):
            force_logout()
            st.rerun()
    
    # App Header Card
    st.markdown(f"""
        <div class="header-card">
            <div>
                <div class="header-title">Tra cứu DAT HV</div>
                <div class="header-subtitle">Hệ thống đồng bộ dữ liệu Tổng cục Đường bộ</div>
            </div>
            <div style="text-align: right;">
                <div style="font-size: 1.1rem; font-weight: 600; color: var(--text-main);">👤 {st.session_state.dat_current_user}</div>
                <div class="badge badge-success" style="margin-top: 0.25rem;">🟢 Đã đăng nhập</div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    
    # Search Card
    st.markdown('<div class="search-card">', unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([5, 3, 2])
    
    with col1:
        search_query = st.text_input(
            "Mã học viên / CCCD / Họ tên",
            placeholder="Nhập CCCD hoặc Họ và tên học viên",
            key="search_query"
        )
    
    with col2:
        course_options = ["Tất cả các khóa"] + [f"{v} ({k})" for k, v in st.session_state.dat_courses.items() if k != "ALL"]
        selected = st.selectbox(
            "Chọn khóa học",
            course_options,
            key="search_course"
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
        search_clicked = st.button("TÌM KIẾM", type="primary", use_container_width=True)
    
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Handle search
    if search_clicked:
        if not search_query.strip():
            st.warning("⚠️ Vui lòng nhập CCCD hoặc Tên học viên!")
        elif not st.session_state.dat_website_logged_in:
            st.error("❌ Chưa kết nối DAT Website! Vui lòng đợi hoặc nhấn 'Kết nối lại'")
        else:
            with st.spinner("🔍 Đang tra cứu thông tin học viên..."):
                # Split search query by comma for multiple search
                queries = [q.strip() for q in search_query.split(',') if q.strip()]
                all_results_dict = {} # Key: student_id or cccd
                
                for q in queries:
                    # Inner spinner for each query if multiple
                    msg_pre = f"[{q}] " if len(queries) > 1 else ""
                    results, msg = st.session_state.dat_scraper.search_student(
                        selected_course, 
                        q
                    )
                    
                    # Check if we need Selenium fallback
                    need_selenium = False
                    if not results:
                        need_selenium = True
                    elif results and (not results[0].get('Mã khoá') or results[0].get('Mã khoá') == 'N/A'):
                        need_selenium = True
                    
                    if need_selenium:
                        selenium_results = get_student_data_selenium(
                            q,
                            selected_course,
                            "92005",
                            "@92005@"
                        )
                        if selenium_results:
                            results = selenium_results
                    
                    # Merge results (using CCCD or Name+Dob as key)
                    if results:
                        for student in results:
                            key = student.get('CCCD') or student.get('Mã học viên') or f"{student.get('Họ và tên')}_{student.get('Ngày sinh')}"
                            if key not in all_results_dict:
                                all_results_dict[key] = student
                
                final_results = list(all_results_dict.values())
                
                if final_results:
                    st.session_state.dat_search_results = final_results
                    st.success(f"✅ Tìm thấy tổng cộng {len(final_results)} học viên!")
                else:
                    st.warning(f"⚠️ Không tìm thấy học viên tương ứng với các từ khóa.")
    
    # Display Results with Images
    if st.session_state.dat_search_results:
        # Pagination for results
        results_per_page = 5
        total_results = len(st.session_state.dat_search_results)
        num_pages = (total_results + results_per_page - 1) // results_per_page
        
        if num_pages > 1:
            col_p1, col_p2, col_p3 = st.columns([1, 2, 1])
            with col_p2:
                page_num = st.number_input(f"Trang (1-{num_pages})", min_value=1, max_value=num_pages, value=1)
            start_idx = (page_num - 1) * results_per_page
            end_idx = min(start_idx + results_per_page, total_results)
            display_results = st.session_state.dat_search_results[start_idx:end_idx]
            st.info(f"Hiển thị {start_idx + 1}-{end_idx} trong tổng số {total_results} học viên")
        else:
            display_results = st.session_state.dat_search_results

        for idx, student in enumerate(display_results):
            with st.container():
                st.markdown('<div class="result-card">', unsafe_allow_html=True)
                
                # Header with name
                st.markdown(f"""
                    <div style="margin-bottom: 1.5rem; border-bottom: 1px solid var(--border-color); padding-bottom: 1rem;">
                        <h3 style="margin: 0; font-size: 1.5rem; color: var(--text-main); font-weight: 700;">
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
                    st.markdown('<div class="student-wrapper">', unsafe_allow_html=True)
                    display_student_image(
                        image_url if image_url else None, 
                        st.session_state.get('dat_scraper'),
                        ma_hv,
                        base64_data,
                        img_html,
                        student
                    )
                    st.markdown('</div>', unsafe_allow_html=True)
                
                with col_info:
                    # Row 1: Basic Info
                    course_display = student.get('Mã khoá', '')
                    cccd = student.get('CCCD', '')
                    
                    if not course_display or course_display == 'N/A' or course_display == '.':
                        if cccd:
                            with st.spinner(f"🔄 Đang cập nhật khóa học..."):
                                course_display = get_course_selenium(cccd, "ALL", "92005", "@92005@")
                                if course_display: student['Mã khoá'] = course_display
                    if not course_display or course_display == '.': course_display = 'N/A'
                    
                    c1, c2, c3 = st.columns(3)
                    with c1:
                        st.markdown(f"""
                            <div class="stat-box">
                                <div class="info-label">🆔 CCCD</div>
                                <div class="info-val">{student.get('CCCD', 'N/A')}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"""
                            <div class="stat-box">
                                <div class="info-label">📅 Ngày sinh</div>
                                <div class="info-val">{student.get('Ngày sinh', 'N/A')}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    with c3:
                        st.markdown(f"""
                            <div class="stat-box">
                                <div class="info-label">📚 Khóa học</div>
                                <div class="info-val" style="font-size:1rem;">{course_display[:30]}{'...' if len(str(course_display)) > 30 else ''}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Row 2: Training Stats
                    c4, c5, c6, c7 = st.columns(4)
                    
                    def parse_value(value, default=0):
                        try:
                            if isinstance(value, (int, float)): return float(value)
                            if value and str(value).strip():
                                val_str = str(value).split('(')[0].lower()
                                if 'h' in val_str:
                                    parts = val_str.split('h')
                                    h = float(re.sub(r'[^\d\.]', '', parts[0])) if parts[0] else 0
                                    m = float(re.sub(r'[^\d\.]', '', parts[1])) if len(parts) > 1 and parts[1] else 0
                                    return h + (m / 60.0)
                                clean_str = re.sub(r'[^\d\.,]', '', val_str).replace(',', '.')
                                return float(clean_str)
                            return default
                        except: return default
                    
                    def var_color(display_str, val, threshold):
                        if "(Đủ)" in display_str: return "var(--success-text)"
                        if "(Còn" in display_str: return "var(--danger-text)"
                        return "var(--success-text)" if val >= threshold else "var(--danger-text)"
                    
                    course_name = course_display if course_display else ''
                    THRESHOLDS = get_training_requirements(course_name)
                    
                    # Km
                    km_display = str(student.get('Tổng km', '0'))
                    km_val = parse_value(km_display)
                    km_color = var_color(km_display, km_val, THRESHOLDS['km'])
                    with c4:
                        st.markdown(f"""
                            <div class="stat-box" style="border-bottom: 2px solid {km_color};">
                                <div class="info-label">📏 Tổng km</div>
                                <div class="info-val" style="color: {km_color};">{km_display}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Gio
                    gio_display = str(student.get('Tổng giờ', '0'))
                    gio_val = parse_value(gio_display)
                    gio_color = var_color(gio_display, gio_val, THRESHOLDS['gio'])
                    with c5:
                        st.markdown(f"""
                            <div class="stat-box" style="border-bottom: 2px solid {gio_color};">
                                <div class="info-label">⏱️ Tổng giờ</div>
                                <div class="info-val" style="color: {gio_color};">{gio_display}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # Dem
                    dem_display = str(student.get('Đêm', '0'))
                    dem_val = parse_value(dem_display)
                    dem_color = var_color(dem_display, dem_val, THRESHOLDS['dem'])
                    with c6:
                        st.markdown(f"""
                            <div class="stat-box" style="border-bottom: 2px solid {dem_color};">
                                <div class="info-label">🌙 Giờ đêm</div>
                                <div class="info-val" style="color: {dem_color};">{dem_display}</div>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    # STD
                    std_display = str(student.get('STĐ', '0'))
                    std_color = var_color(std_display, parse_value(std_display), 0.1) # Must be > 0
                    if std_display in ["None", "", "N/A"]: std_display = "0"
                    with c7:
                        st.markdown(f"""
                            <div class="stat-box" style="border-bottom: 2px solid {std_color};">
                                <div class="info-label">🚗 Giờ STĐ</div>
                                <div class="info-val" style="color: {std_color};">{std_display}</div>
                            </div>
                        """, unsafe_allow_html=True)
                
                st.markdown('</div>', unsafe_allow_html=True)
    
    # No results message
    elif not st.session_state.dat_search_results and not search_clicked:
        st.markdown("""
            <div style="text-align: center; padding: 4rem; color: var(--text-muted);">
                <div style="font-size: 3rem; margin-bottom: 1rem; opacity: 0.5;">🔍</div>
                <div style="font-size: 1.25rem; font-weight: 600; margin-bottom: 0.5rem; color: var(--text-main);">Chào mừng đến với hệ thống Tra cứu DAT</div>
                <div style="font-size: 1rem;">Nhập CCCD hoặc Tên học viên để tiến hành kiểm tra dữ liệu từ Tổng Cục Đường Bộ.</div>
            </div>
        """, unsafe_allow_html=True)

# ============================================
# MAIN EXECUTION
# ============================================
init_dat_session_state()

# Hiển thị trang tra cứu trực tiếp vì đã qua cổng bảo mật ở app.py
show_dat_lookup_page()
