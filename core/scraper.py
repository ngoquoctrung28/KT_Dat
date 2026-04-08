import requests
from bs4 import BeautifulSoup
import re
import os

class DatScraper:
    """Refactored Scraper logic for Taydo Store with Avatar & Progress Metrics"""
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
            self.session.get(self.LOGIN_URL)
            login_data = {
                'txtTaiKhoan': self.username,
                'txtMatKhau': self.password,
                'txtSubmit': 'Đăng Nhập'
            }
            response = self.session.post(self.LOGIN_URL, data=login_data)
            if response.status_code == 200:
                search_page_resp = self.session.get(self.SEARCH_PAGE_URL)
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
            r = self.session.get(self.SEARCH_PAGE_URL)
            # Regex for ListKhoaHoc
            script_match = re.search(r'ListKhoaHoc\s*=\s*(\{.*?\});', r.text, re.DOTALL)
            if script_match:
                js_obj = script_match.group(1)
                pairs = re.findall(r'["\'](.*?)["\']\s*:\s*["\'](.*?)["\']', js_obj)
                for k, v in pairs: self.courses[k] = v
            # Fallback to Bs4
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
        if not self.is_logged_in:
            self.login()
        try:
            search_data = {
                'submitGetHV': course_id,
                'DsKhoaHoc': course_id,
                'MaDK': query
            }
            if not self.courses: self.get_courses()
            for cid, cname in self.courses.items():
                search_data[f'ListKhoaHoc[{cid}]'] = cname
            
            response = self.session.post(self.API_URL, data=search_data)
            return self.parse_student_results(response.text)
        except: return []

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
                    return float(re.findall(r"[-+]?\d*\.\d+|\d+", clean_v)[0]) if clean_v else 0.0
                except: return 0.0

            # Normalization Targets (Typical DAT requirements)
            target_km = 810.0
            target_hours = 24.0
            target_night = 4.0
            target_auto = 3.2

            km = to_float(cols[7]) if len(cols) > 7 else 0.0
            hours = to_float(cols[8]) if len(cols) > 8 else 0.0
            night = to_float(cols[9]) if len(cols) > 9 else 0.0
            auto = to_float(cols[10]) if len(cols) > 10 else 0.0

            results.append({
                'id': cols[2].get_text(strip=True).split()[0] if len(cols) > 2 else "N/A",
                'full_name': cols[5].get_text(strip=True).upper() if len(cols) > 5 else "N/A",
                'cccd': cols[3].get_text(strip=True) if len(cols) > 3 else "N/A",
                'course': cols[4].get_text(strip=True) if len(cols) > 4 else "N/A",
                'dob': cols[6].get_text(strip=True) if len(cols) > 6 else "N/A",
                'avatar': img_base64,
                'metrics': {
                    'km': {'val': km, 'target': target_km, 'pct': min(100, int(km/target_km*100))},
                    'hours': {'val': hours, 'target': target_hours, 'pct': min(100, int(hours/target_hours*100))},
                    'night': {'val': night, 'target': target_night, 'pct': min(100, int(night/target_night*100))},
                    'auto': {'val': auto, 'target': target_auto, 'pct': min(100, int(auto/target_auto*100))}
                }
            })
        return results

# Singleton for the app
scraper = DatScraper()
