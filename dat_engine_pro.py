import requests
import json
import time
import re
import unicodedata
import gc
from bs4 import BeautifulSoup

# --- UTILS ---
def normalize_text(s, accent_insensitive=False):
    """Normalizes string: NFC, lowercase, single-spaced"""
    if not s: return ""
    s = unicodedata.normalize('NFC', str(s))
    s = " ".join(s.lower().split())
    if accent_insensitive:
        s = unicodedata.normalize('NFD', s)
        s = "".join([c for c in s if unicodedata.category(c) != 'Mn'])
        s = s.replace('đ', 'd')
        return unicodedata.normalize('NFC', s)
    return s

def format_duration(hours_float):
    """Converts decimal hours to 1h57p format"""
    try:
        if hours_float is None: return "0h00p"
        h = int(hours_float)
        m = int(round((hours_float - h) * 60))
        if m == 60: h += 1; m = 0
        return f"{h}h{m:02d}p"
    except: return "0h00p"

# --- ENGINE COMPONENTS ---

class Server1Scraper:
    """Primary Scraper for Taydo Portal (Name & Course optimized)"""
    BASE_URL = "http://dat.taydo.store:55"
    API_URL = f"{BASE_URL}/getHvSoNhieu.php"
    SEARCH_PAGE_URL = f"{BASE_URL}/indexTraCuuKetQua.php"

    def __init__(self, user="92005", pwd="@92005@"):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8",
            "Accept-Language": "vi,en;q=0.9"
        })
        self.user = user
        self.pwd = pwd
        self.logged_in = False
        self.courses = {}

    def login(self):
        try:
            url = f"{self.BASE_URL}/index.php"
            data = {'txtTaiKhoan': self.user, 'txtMatKhau': self.pwd, 'txtSubmit': 'Đăng Nhập'}
            resp = self.session.post(url, data=data, timeout=12)
            if resp.status_code == 200:
                dashboards = [self.SEARCH_PAGE_URL, f"{self.BASE_URL}/tim-kiem-hv-ct.php", f"{self.BASE_URL}/indexCapNhatHocVien.php"]
                for db in dashboards:
                    check = self.session.get(db, timeout=10)
                    if "TRA CỨU" in check.text or "HỌC VIÊN" in check.text:
                        self.SEARCH_PAGE_URL = db
                        self.logged_in = True
                        return True
            return False
        except: return False

    def get_courses(self):
        if not self.logged_in: self.login()
        try:
            r = self.session.get(self.SEARCH_PAGE_URL, timeout=12)
            script_match = re.search(r'ListKhoaHoc\s*=\s*(\{.*?\});', r.text, re.DOTALL)
            if script_match:
                js_obj = script_match.group(1)
                pairs = re.findall(r'["\'](.*?)["\']\s*:\s*["\'](.*?)["\']', js_obj)
                for k, v in pairs: self.courses[k] = v
            soup = BeautifulSoup(r.text, 'html.parser')
            selects = soup.find_all('select')
            for sel in selects:
                if sel.get('id') in ['DsKhoaHoc', 'ListKhoaHoc']:
                    for opt in sel.find_all('option'):
                        val, txt = opt.get('value'), opt.get_text(strip=True)
                        if val and val != "ALL": self.courses[val] = txt
        except: pass
        return self.courses

    def search_by_name(self, name, course_id="ALL"):
        """Fetch results from Server 1 using Name and Course Filter"""
        if not self.logged_in: self.login()
        if not self.courses: self.get_courses()
        
        # Build payload optimized for Name search
        base_payload = {
            'MaHocVien': str(name).strip(),
            'MaDK': str(name).strip(),
            'DsKhoaHoc': course_id,
            'ListKhoaHoc': course_id
        }
        for cid, cname in self.courses.items():
            base_payload[f'ListKhoaHoc[{cid}]'] = cname

        triggers = ['Tim Kiem', 'Tìm kiếm', 'Xem', 'Tra cứu']
        for trigger in triggers:
            try:
                payload = base_payload.copy()
                payload['submitGetHV'] = trigger
                resp = self.session.post(self.API_URL, data=payload, timeout=12)
                results = list(self._parse_html(resp.text))
                if results:
                    yield from results
                    return
            except: continue

    def _parse_html(self, html):
        if not html or "<tr" not in html.lower(): return
        try:
            soup = BeautifulSoup(html, 'html.parser')
            rows = soup.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) < 10: continue
                
                # Image extraction
                img_tag = row.find('img')
                avatar = None
                if img_tag and img_tag.get('src'):
                    src = img_tag['src']
                    if src.startswith('data:image'):
                        avatar = src
                    elif src.strip():
                        # Handle relative paths for Taydo portal
                        avatar = f"{self.BASE_URL}/{src.lstrip('/')}"

                cccd = cols[3].get_text(strip=True)
                name = cols[5].get_text(strip=True).upper()
                course = cols[4].get_text(strip=True)
                
                def to_f(v_idx):
                    try: 
                        txt = cols[v_idx].get_text(strip=True).replace(',', '.')
                        if not txt: return 0.0
                        m = re.search(r'(\d+)[h:p](\d+)', txt)
                        if m: return float(m.group(1)) + float(m.group(2))/60.0
                        match = re.search(r"[-+]?\d*\.\d+|\d+", txt)
                        return float(match.group(0)) if match else 0.0
                    except: return 0.0

                yield {
                    "id": cols[2].get_text(strip=True),
                    "full_name": name, "cccd": cccd, "course": course,
                    "km": to_f(7), "hrs": to_f(8), "night": to_f(9),
                    "source": "Server Chính (Taydo)",
                    "avatar": avatar
                }
        except: pass

    def fetch_sessions(self, student_id):
        """
        Fetch individual driving sessions for a specific student ID.
        Target: getHvSoNhieu.php with submitGetHV='Chi tiết'
        """
        if not self.logged_in: self.login()
        
        payload = {
            'MaHocVien': str(student_id).strip(),
            'MaDK': str(student_id).strip(),
            'submitGetHV': 'Chi tiết'
        }
        
        try:
            # Using same API URL as student search but with 'Chi tiết' trigger
            resp = self.session.post(self.API_URL, data=payload, timeout=12)
            if resp.status_code == 200:
                return list(self._parse_sessions_html(resp.text))
        except: pass
        return []

    def _parse_sessions_html(self, html):
        """Parses the detailed sessions table from the portal response"""
        if not html or "<tr" not in html.lower(): return
        try:
            soup = BeautifulSoup(html, 'html.parser')
            tables = soup.find_all('table')
            if len(tables) < 2: return # Expecting summary table + sessions table
            
            # The last table is usually the sessions list in this portal's structure
            session_table = tables[-1]
            rows = session_table.find_all('tr')
            
            for row in rows:
                cols = row.find_all('td')
                if len(cols) < 6: continue
                
                # Robustly skip header rows
                first_col = cols[0].get_text(strip=True).upper()
                if "STT" in first_col or "BẮT ĐẦU" in first_col:
                    continue
                
                # Format: STT | Bắt đầu | Kết thúc | KM | Giờ | Trạng thái
                start_raw = cols[1].get_text(strip=True)
                end_raw = cols[2].get_text(strip=True)
                km_raw = cols[3].get_text(strip=True).replace(',', '.')
                hrs_raw = cols[4].get_text(strip=True).replace(',', '.')
                
                # Skip if date is empty
                if not start_raw: continue
                
                try: km = float(re.search(r"[-+]?\d*\.\d+|\d+", km_raw).group(0))
                except: km = 0.0
                
                try:
                    m = re.search(r'(\d+)h(\d+)', hrs_raw)
                    if m: hrs = float(m.group(1)) + float(m.group(2))/60.0
                    else: hrs = float(re.search(r"[-+]?\d*\.\d+|\d+", hrs_raw).group(0))
                except: hrs = 0.0

                yield {
                    "start": start_raw,
                    "end": end_raw,
                    "km": km,
                    "hrs": hrs,
                    "display_hrs": hrs_raw,
                    "status": cols[5].get_text(strip=True) if len(cols) > 5 else "Hợp lệ"
                }

        except: pass


class Server2Scraper:
    """Secondary Scraper (Failover) - Name-based only"""
    BASE_URL = "http://116.102.98.199:7782/api"
    LOGIN_URL = f"{BASE_URL}/login"
    SEARCH_URL = f"{BASE_URL}/Trainee/Search"

    def __init__(self, user="ttshcantho", pwd="@ttshcantho"):
        self.session = requests.Session()
        self.user = user
        self.pwd = pwd
        self.token = None
        self.is_down = False

    def login(self):
        try:
            payload = {"username": self.user, "password": self.pwd}
            resp = self.session.post(self.LOGIN_URL, json=payload, timeout=10)
            if resp.status_code == 200:
                self.token = resp.json().get('token')
                if self.token:
                    self.session.headers.update({"Authorization": f"Bearer {self.token}"})
                    self.is_down = False
                    return True
            return False
        except: 
            self.is_down = True
            return False

    def search_by_name(self, name):
        if not self.token: 
            if not self.login(): return
        try:
            payload = {"searchTerm": str(name).strip(), "page": 1, "pageSize": 50}
            resp = self.session.post(self.SEARCH_URL, json=payload, timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get('items') or []:
                    def parse_dur(val):
                        if isinstance(val, (int, float)): return float(val)
                        if isinstance(val, str) and 'h' in val:
                            m = re.search(r'(\d+)h(\d+)', val)
                            if m: return float(m.group(1)) + float(m.group(2))/60.0
                        return 0.0
                    yield {
                        "id": f"S2_{item.get('traineeCode') or item.get('idCard')}",
                        "full_name": (item.get('traineeName') or "N/A").upper(),
                        "cccd": item.get('idCard') or "N/A",
                        "course": item.get('courseName') or "N/A",
                        "km": float(item.get('totalDistance') or 0),
                        "hrs": parse_dur(item.get('totalDuration')),
                        "night": float(item.get('totalNightDistance') or 0),
                        "source": "Server Dự phòng (Ekotek)"
                    }
        except: self.is_down = True

class DatEnginePro:
    """MASTER ENGINE (STRICTLY NAME + COURSE)"""
    def __init__(self):
        self.s1 = Server1Scraper()
        self.s2 = Server2Scraper()

    def get_student_data(self, input_name, course_filter=None):
        """
        Unified Name Search Across Failover Servers.
        Removes CCCD-based priority and treats all inputs as Names.
        """
        results = []
        
        # 1. Resolve Course ID for Server 1
        cid = "ALL"
        if course_filter:
            self.s1.get_courses()
            for k, v in self.s1.courses.items():
                if v == course_filter: cid = k; break

        # Phase 1: Search Server 1 by Name
        for record in self.s1.search_by_name(input_name, course_id=cid):
            # Strict filtering to ensure data accuracy if multiple names match
            if course_filter:
                r_course = normalize_text(record['course'], accent_insensitive=True)
                f_course = normalize_text(course_filter, accent_insensitive=True)
                if f_course in r_course or r_course in f_course:
                    results.append(self._normalize(record))
            else:
                results.append(self._normalize(record))
                
        # Phase 2: Failover to Server 2 by Name if S1 results are empty
        if not results:
            for record in self.s2.search_by_name(input_name):
                if course_filter:
                    r_course = normalize_text(record['course'], accent_insensitive=True)
                    f_course = normalize_text(course_filter, accent_insensitive=True)
                    if f_course in r_course or r_course in f_course:
                        results.append(self._normalize(record))
                else:
                    results.append(self._normalize(record))
        
        gc.collect() 
        return results

    def _normalize(self, raw):
        cn = str(raw.get('course', '')).upper()
        t_km, t_h, t_n = 810.0, 20.0, 2.0
        if "B1" in cn: t_km, t_h, t_n = 710.0, 12.0, 2.0
        elif "C1" in cn: t_km, t_h, t_n = 825.0, 24.0, 1.5
        elif "C" in cn: t_km, t_h, t_n = 825.0, 24.0, 4.0
        def pct(v, t): return int((v/t)*100) if t > 0 else 0
        km, hrs, night = raw.get('km', 0.0), raw.get('hrs', 0.0), raw.get('night', 0.0)
        return {
            "id": raw.get('id', 'N/A'), 
            "full_name": raw.get('full_name', 'N/A'),
            "cccd": raw.get('cccd', 'N/A'), 
            "course": raw.get('course', 'N/A'),
            "short_course": raw.get('course', 'N/A').split()[-1] if ' ' in str(raw.get('course','')) else raw.get('course','N/A'),
            "metrics": {
                "km": {"val": round(km, 2), "target": t_km, "pct": pct(km, t_km), "display_val": f"{km:.1f} km", "display_target": f"{int(t_km)} km"},
                "hours": {"val": round(hrs, 2), "target": t_h, "pct": pct(hrs, t_h), "display_val": format_duration(hrs), "display_target": f"{int(t_h)}h00p"},
                "night": {"val": round(night, 2), "target": t_n, "pct": pct(night, t_n), "display_val": format_duration(night), "display_target": f"{int(t_n)}h00p"}
            },
            "source": raw.get('source', 'Vô danh'),
            "avatar": raw.get('avatar', None)
        }
