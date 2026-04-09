import requests
from bs4 import BeautifulSoup
import re
import streamlit as st
import pandas as pd
import os
import io
import jinja2
import streamlit.components.v1 as components
import concurrent.futures
import threading
import unicodedata

def format_duration(hours_float):
    """Converts decimal hours to HhMMp format (e.g., 1.95 -> 1h57p)"""
    try:
        h = int(hours_float)
        m = int(round((hours_float - h) * 60))
        if m == 60:
            h += 1
            m = 0
        return f"{h}h{m:02d}p"
    except:
        return "0h00p"

def format_km(km_float):
    """Formats KM to 2 decimal places with 'km' suffix"""
    try:
        return f"{km_float:,.2f} km"
    except:
        return "0.00 km"

def normalize_text(s, accent_insensitive=False):
    """Normalizes string for robust matching: NFC, lowercase, single-spaced"""
    if not s: return ""
    # 1. Unicode Normalization (NFC)
    s = unicodedata.normalize('NFC', str(s))
    # 2. Lowercase & Whitespace
    s = " ".join(s.lower().split())
    
    if accent_insensitive:
        # Decompose for accent removal
        s = unicodedata.normalize('NFD', s)
        s = "".join([c for c in s if unicodedata.category(c) != 'Mn'])
        s = s.replace('đ', 'd')
        return unicodedata.normalize('NFC', s)
    return s

# --- GLOBAL CONCURRENCY CONTROL ---
# This ensures that even with 200 users, only 10 simultaneous requests hit the target server.
# This prevents IP bans and high RAM usage spikes.
GLOBAL_SCRAPE_SEMAPHORE = threading.Semaphore(10)

class DatScraper:
    """Core Scraper logic for Taydo Store with Avatar & Progress Metrics"""
    BASE_URL = "http://dat.taydo.store:55"
    LOGIN_URL = f"{BASE_URL}/index.php"
    SEARCH_PAGE_URL = f"{BASE_URL}/tim-kiem-hv-ct.php"
    API_URL = f"{BASE_URL}/getHvSoNhieu.php"

    def __init__(self, username=None, password=None):
        self.username = username or "92005"
        self.password = password or "@92005@"
        self.session = requests.Session()
        self.is_logged_in = False
        self.courses = {}

    def login(self):
        try:
            self.session = requests.Session()
            self.session.headers.update({
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            })
            self.session.get(self.LOGIN_URL, timeout=10)
            login_data = {
                'txtTaiKhoan': self.username,
                'txtMatKhau': self.password,
                'txtSubmit': 'Đăng Nhập'
            }
            response = self.session.post(self.LOGIN_URL, data=login_data, timeout=10)
            if response.status_code == 200:
                search_page_resp = self.session.get(self.SEARCH_PAGE_URL, timeout=10)
                if "TRA CỨU KẾT QUẢ DAT" in search_page_resp.text:
                    self.is_logged_in = True
                    return True, "Success"
            return False, "Login failed"
        except Exception as e:
            return False, str(e)

    def get_courses(self):
        if not self.is_logged_in:
            self.login()
        try:
            r = self.session.get(self.SEARCH_PAGE_URL, timeout=10)
            script_match = re.search(r'ListKhoaHoc\s*=\s*(\{.*?\});', r.text, re.DOTALL)
            if script_match:
                js_obj = script_match.group(1)
                pairs = re.findall(r'["\'](.*?)["\']\s*:\s*["\'](.*?)["\']', js_obj)
                for k, v in pairs: self.courses[k] = v
            soup = BeautifulSoup(r.text, 'html.parser')
            select = soup.find('select', {'id': 'DsKhoaHoc'})
            if select:
                for opt in select.find_all('option'):
                    val = opt.get('value')
                    txt = opt.get_text(strip=True)
                    if val and val != "ALL" and txt:
                        self.courses[val] = txt
            return self.courses
        except: return {}

    def search_student(self, course_id="ALL", query=""):
        """Search student with Global Throttling to handle high concurrency"""
        if not self.is_logged_in:
            self.login()
        
        # Use SEMAPHORE to regulate 200+ users
        with GLOBAL_SCRAPE_SEMAPHORE:
            try:
                search_data = {'submitGetHV': course_id, 'DsKhoaHoc': course_id, 'MaDK': query}
                if not self.courses: self.get_courses()
                for cid, cname in self.courses.items():
                    search_data[f'ListKhoaHoc[{cid}]'] = cname
                
                # Hardened timeout for high-concurrency stability
                response = self.session.post(self.API_URL, data=search_data, timeout=15)
                results = self.parse_student_results(response.text)
                
                # --- FALLBACK LOGIC ---
                # If no results, try with submitGetHV="Xem" (often required by these portals)
                if not results and search_data.get('submitGetHV') != "Xem":
                    search_data['submitGetHV'] = "Xem"
                    response = self.session.post(self.API_URL, data=search_data, timeout=15)
                    results = self.parse_student_results(response.text)
                
                return results
            except Exception as e:
                # Silently fail in thread
                return []
    def parse_student_results(self, html):
        if not html: return []
        tr_parts = re.split(r'(?i)<tr', html)
        results = []
        for i, part in enumerate(tr_parts[1:]):
            row_html = "<table><tr" + part + "</tr></table>"
            row_soup = BeautifulSoup(row_html, 'html.parser')
            row = row_soup.find('tr')
            if not row: continue
            cols = row.find_all('td')
            if len(cols) < 6: continue
            img_tag = row.find('img')
            img_base64 = img_tag['src'] if img_tag and img_tag.get('src', '').startswith('data:image') else None

            def to_float(v):
                try: 
                    clean_v = v.get_text(strip=True).replace(',', '.')
                    # Check for time formats like 1h57 or 1:57
                    time_match = re.search(r'(\d+)[h:p](\d+)', clean_v, re.IGNORECASE)
                    if time_match:
                        h, m = time_match.groups()
                        return float(h) + float(m)/60.0
                    
                    # Fallback to standard float
                    nums = re.findall(r"[-+]?\d*\.\d+|\d+", clean_v)
                    return float(nums[0]) if nums else 0.0
                except: return 0.0

            course = cols[4].get_text(strip=True) if len(cols) > 4 else "N/A"
            cn = course.upper()
            
            # Hard-Synced Targets with User Specifications
            target_km, target_hours, target_night, target_auto = 810.0, 24.0, 4.0, 3.2
            
            if "B-C" in cn or "B LÊN C" in cn:
                target_km, target_hours, target_night = 210.0, 5.0, 1.0
            elif "C" in cn: # Covers C1, HẠNG C
                target_km, target_hours, target_night = 825.0, 24.0, 1.5
            elif "B1" in cn: # Covers B01, B11
                target_km, target_hours, target_night = 710.0, 12.0, 2.0
            elif "B2" in cn or "HẠNG B" in cn or " B " in cn:
                target_km, target_hours, target_night = 810.0, 20.0, 2.0

            km = to_float(cols[7]) if len(cols) > 7 else 0.0
            hours = to_float(cols[8]) if len(cols) > 8 else 0.0
            night = to_float(cols[9]) if len(cols) > 9 else 0.0
            auto = to_float(cols[10]) if len(cols) > 10 else 0.0

            results.append({
                'id': cols[2].get_text(strip=True).split()[0] if len(cols) > 2 else "N/A",
                'full_name': cols[5].get_text(strip=True).upper() if len(cols) > 5 else "N/A",
                'cccd': cols[3].get_text(strip=True) if len(cols) > 3 else "N/A",
                'course': course,
                'short_course': course.split()[-1] if course != "N/A" else "---",
                'avatar': img_base64,
                'metrics': {
                    'km': {
                        'val': km, 
                        'target': target_km, 
                        'pct': int(km/target_km*100),
                        'display_val': format_km(km),
                        'display_target': f"{int(target_km)} km"
                    },
                    'hours': {
                        'val': hours, 
                        'target': target_hours, 
                        'pct': int(hours/target_hours*100),
                        'display_val': format_duration(hours),
                        'display_target': f"{int(target_hours)}h00p"
                    },
                    'night': {
                        'val': night, 
                        'target': target_night, 
                        'pct': int(night/target_night*100),
                        'display_val': format_duration(night),
                        'display_target': format_duration(target_night)
                    },
                    'auto': {
                        'val': auto, 
                        'target': target_auto, 
                        'pct': int(auto/target_auto*100),
                        'display_val': format_duration(auto),
                        'display_target': format_duration(target_auto)
                    }
                }
            })
        return results

# --- CACHING LAYER ---
# This ensures that if 200 users search for the same student, 
# we only hit the target server ONCE.
@st.cache_data(ttl=300, show_spinner=False)
def fetch_dat_server_data(username, password, course_id, query):
    """Standalone cached function to bridge between the scraper and UI"""
    temp_scraper = DatScraper(username, password)
    return temp_scraper.search_student(course_id, query)

def render_user_search_ui():
    """Unified Premium Search UI supporting Multi-Student Results"""
    if 'scraper' not in st.session_state:
        st.session_state.scraper = DatScraper()
    if 'search_results' not in st.session_state:
        st.session_state.search_results = []
    if 'selected_record' not in st.session_state:
        st.session_state.selected_record = None

    scraper = st.session_state.scraper
    
    with st.sidebar:
        st.markdown("### 🔎 Tra cứu học viên")
        with st.spinner("Đang tải khóa học..."):
            courses = scraper.get_courses()
        
        if not courses:
            st.error("Không thể lấy danh sách khóa!")
            if st.button("Thử lại"): st.rerun()
            course_options = ["---"]
        else:
            course_options = ["--- Chọn khóa học ---", "🌐 Tất cả các khóa (Tìm sâu)"] + list(courses.values())
        
        selected_course = st.selectbox("Khóa học", options=course_options)
        student_name = st.text_input("Họ và tên hoặc CCCD", placeholder="Ví dụ: Bình, An")
        
        if st.button("🚀 TRA CỨU HỆ THỐNG", use_container_width=True, type="primary"):
            if selected_course.startswith("---") or not student_name.strip():
                st.error("Vui lòng chọn khóa và nhập tên học viên!")
            else:
                # 1. HYBRID SEARCH: Check local cache database first for registered users
                # This makes searching for our own students INSTANT.
                from core.supabase_manager import db_supabase
                local_users = db_supabase.get_all_users()
                
                # Parse Multiple Names
                search_queries = [n.strip() for n in student_name.split(',')]
                search_queries = [q for q in search_queries if q] # Filter empty
                
                # Search targets
                all_matches = []
                
                # Check for matches in our own Supabase DB first
                for q in search_queries:
                    q_norm = normalize_text(q)
                    q_no_accent = normalize_text(q, True)
                    
                    for u in local_users:
                        u_cccd = u.get('cccd', '').strip()
                        u_name_real = u.get('full_name_real', u.get('username', ''))
                        u_name_norm = normalize_text(u_name_real)
                        u_name_no_accent = normalize_text(u_name_real, True)
                        
                        # Match by CCCD or Name (robust match)
                        is_match = (
                            (u_cccd and q_norm.replace(" ", "") == u_cccd.replace(" ", "")) or 
                            (q_norm in u_name_norm) or 
                            (len(q_no_accent) > 3 and q_no_accent in u_name_no_accent) # Fuzzy match if query is long enough
                        )
                        
                        if is_match:
                            cache = u.get('metrics_cache')
                            if cache:
                                # Found in cache! Add to results
                                cache['_is_cached'] = True
                                cache['_last_update'] = u.get('last_cache_update')
                                all_matches.append(cache)

                # 2. PERFORM LIVE SCRAPE for remaining queries/missing data
                # Determine Search Mode
                search_all_courses = (selected_course == "🌐 Tất cả các khóa (Tìm sâu)")
                
                # Prepare target course list
                target_cids = []
                if search_all_courses:
                    target_cids = list(courses.keys())
                else:
                    for k, v in courses.items():
                        if v == selected_course:
                            target_cids = [k]
                            break

                progress_bar = st.progress(0)
                status_text = st.empty()
                
                with st.spinner("Đang truy xuất dữ liệu..."):
                    # Create a list of capture tasks for parallel execution
                    search_tasks = []
                    for cid in target_cids:
                        for q in search_queries:
                            search_tasks.append((cid, q))
                    
                    total_tasks = len(search_tasks)
                    status_text.markdown(f"🚀 **Đang phân tích {total_tasks} luồng dữ liệu song song...**")
                    
                    # Execute in Parallel using ThreadPoolExecutor
                    # 10 workers ensures speed without overwhelming the server
                    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
                        # Helper for cached parallel search (internal usage)
                        def cached_search(c, q):
                            # Use the global cached function to reduce server load
                            return fetch_dat_server_data(scraper.username, scraper.password, c, q)

                        # Map search function to each task
                        future_to_task = {executor.submit(cached_search, task[0], task[1]): task for task in search_tasks}
                        
                        completed = 0
                        for future in concurrent.futures.as_completed(future_to_task):
                            completed += 1
                            task_cid, task_q = future_to_task[future]
                            
                            try:
                                results = future.result()
                                q_norm = normalize_text(task_q)
                                q_no_accent = normalize_text(task_q, True)
                                
                                for r in results:
                                    r_name_norm = normalize_text(r['full_name'])
                                    r_name_no_accent = normalize_text(r['full_name'], True)
                                    r_cccd = r['cccd'].replace(" ", "")
                                    
                                    # Secondary robust filter for quality
                                    is_match = (
                                        (q_norm in r_name_norm) or 
                                        (q_norm.replace(" ", "") in r_cccd) or
                                        (len(q_no_accent) > 3 and q_no_accent in r_name_no_accent)
                                    )
                                    
                                    if is_match:
                                        all_matches.append(r)
                            except Exception as e:
                                pass
                            
                            # Update progress periodically to keep the connection alive
                            if search_all_courses:
                                progress_bar.progress(completed / total_tasks)
                    
                    # Clean up Progress UI
                    progress_bar.empty()
                    status_text.empty()
                    
                    # High-Efficiency De-duplication (using ID + Course as unique key)
                    unique_matches = []
                    seen_keys = set()
                    for m in all_matches:
                        unique_key = f"{m['id']}_{m['course']}"
                        if unique_key not in seen_keys:
                            if m.get('_is_cached'):
                                st.toast(f"⚡ Đã lấy dữ liệu lưu trữ cho {m['full_name']}")
                            unique_matches.append(m)
                            seen_keys.add(unique_key)
                    
                    if unique_matches:
                        st.session_state.search_results = unique_matches
                        # Auto-select if only one
                        if len(unique_matches) == 1:
                            st.session_state.selected_record = unique_matches[0]
                        else:
                            st.session_state.selected_record = None
                            st.toast(f"✅ Đã tìm thấy {len(unique_matches)} kết quả khớp!")
                    else:
                        st.session_state.search_results = []
                        st.session_state.selected_record = None
                        st.error("❌ Không tìm thấy học viên nào khớp với toàn bộ yêu cầu!")

    # RENDER MAIN DASHBOARD
    template_path = os.path.join("templates", "index.html")
    if os.path.exists(template_path):
        with open(template_path, "r", encoding="utf-8") as f:
            template_str = f.read()
        template = jinja2.Template(template_str)
        
        # Determine current view
        results_count = len(st.session_state.search_results)
        
        # Build UI selection logic if multiple records exist
        if results_count > 1 and not st.session_state.selected_record:
            st.markdown("### 👥 Danh sách Học viên trùng tên")
            st.markdown("💡 *Bấm trực tiếp vào nút Tên học viên để xem báo cáo chi tiết.*")
            
            # Use native Streamlit layouts to completely eliminate component loading errors
            for idx, r in enumerate(st.session_state.search_results):
                with st.container(border=True):
                    col1, col2, col3 = st.columns([1, 4, 2])
                    with col1:
                        if r.get('avatar') and r['avatar'].startswith('data:image'):
                            st.image(r['avatar'], width=60)
                        else:
                            st.image('https://via.placeholder.com/150', width=60)
                    with col2:
                        # Clickable button matching the user's name!
                        if st.button(f"👉 {r['full_name']}", key=f"sel_btn_{idx}", use_container_width=True, type="secondary"):
                            st.session_state.selected_record = r
                            st.rerun()
                        st.markdown(f"<span style='color: #94a3b8; font-size: 0.9rem; font-weight: 500;'>🆔 CCCD: <b style='color: #ffffff;'>{r['cccd']}</b> | 🎓 Khóa: <b style='color: #38bdf8;'>{r['short_course']}</b></span>", unsafe_allow_html=True)
                    with col3:
                        pct = r['metrics']['km']['pct']
                        display_val = r['metrics']['km']['display_val']
                        display_time = r['metrics']['hours']['display_val']
                        col_text = "#10B981" if pct >= 100 else "#F59E0B"
                        st.markdown(f"<div style='text-align:right; font-size:0.8rem; color: #94a3b8; font-weight: 600; padding-top:5px;'>{display_val} - {display_time}<br><span style='color:{col_text}; font-size:1.2rem; font-weight:900;'>{pct}%</span></div>", unsafe_allow_html=True)
            return # Do not render main dashboard below until selected

        # Logic for status text
        rec = st.session_state.selected_record
        if rec:
            # Check completion based on Km, Hours, and Night (auto is excluded as per specs)
            is_completed = (
                rec['metrics']['km']['pct'] >= 100 and
                rec['metrics']['hours']['pct'] >= 100 and
                rec['metrics']['night']['pct'] >= 100
            )
            status_text = "✨ Hoàn thành DAT" if is_completed else "⏳ Chưa hoàn thành DAT"
            status_class = "text-mint border-mint/30 bg-mint/20" if is_completed else "text-accent border-accent/30 bg-accent/20"
            
            # Show cache info if available
            if rec.get('_is_cached'):
                last_up = ""
                if rec.get('_last_update'):
                    try:
                        dt = datetime.fromisoformat(rec['_last_update'].replace('Z', '+00:00'))
                        last_up = f" (Cập nhật: {dt.strftime('%H:%M %d/%m')})"
                    except: pass
                st.markdown(f"<div style='text-align:center; color:#94a3b8; font-size:0.8rem; margin-top:-20px; margin-bottom:10px;'>⚡ Dữ liệu từ kho lưu trữ riêng{last_up}</div>", unsafe_allow_html=True)
        else:
            status_text = ""
            status_class = ""

        html_content = template.render(
            record=st.session_state.selected_record,
            status_text=status_text,
            status_class=status_class
        )
        
        # Add back button if it came from a multi-search
        if st.session_state.selected_record and results_count > 1:
            if st.button("⬅️ Trở lại danh sách", use_container_width=True):
                st.session_state.selected_record = None
                st.rerun()
                
        st.components.v1.html(html_content, height=800, scrolling=True)
    else:
        st.error("Giao diện Premium Dashboard bị thiếu!")
