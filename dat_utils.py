import requests
from bs4 import BeautifulSoup
import re
import json
import pandas as pd
import logging
import os
import streamlit as st
import os

# Disable logging to avoid Streamlit I/O errors
logging.disable(logging.CRITICAL)
logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

class DatScraper:
    BASE_URL = "http://dat.taydo.store:55"
    LOGIN_URL = f"{BASE_URL}/index.php"
    SEARCH_PAGE_URL = f"{BASE_URL}/tim-kiem-hv-ct.php"
    API_URL = f"{BASE_URL}/getHvSoNhieu.php"

    def __init__(self, username=None, password=None):
        # Use env vars for professional deployment, fallback to default
        self.username = username or os.environ.get('DAT_USER', "92005")
        self.password = password or os.environ.get('DAT_PASS', "@92005@")
        self.session = requests.Session()
        self.is_logged_in = False
        self.courses = {} # ID: Name

    def login(self):
        """Performs login to the DAT website."""
        try:
            logger.info(f"Accessing {self.LOGIN_URL}...")
            self.session = requests.Session() 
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
                    return True, "Login successful"
                else:
                    self.is_logged_in = False
                    return False, "Login failed: Content check failed"
            else:
                self.is_logged_in = False
                return False, f"Login failed: Status {response.status_code}"

        except Exception as e:
            self.is_logged_in = False
            return False, str(e)

    def check_session(self, response_text):
        if not response_text: return False
        if 'name="txtTaiKhoan"' in response_text:
            self.is_logged_in = False
            return False
        return True

    @st.cache_data(hash_funcs={"dat_utils.DatScraper": lambda _: None}, ttl=600)
    def get_courses(_self):
        if not _self.is_logged_in:
            success, msg = _self.login()
            if not success: return {}

        try:
            response = _self.session.get(_self.SEARCH_PAGE_URL)
            script_match = re.search(r'ListKhoaHoc\s*=\s*(\{.*?\});', response.text, re.DOTALL)
            if script_match:
                js_obj = script_match.group(1)
                pairs = re.findall(r'["\'](.*?)["\']\s*:\s*["\'](.*?)["\']', js_obj)
                for k, v in pairs: _self.courses[k] = v

            soup = BeautifulSoup(response.text, 'html.parser')
            select = soup.find('select', {'id': 'DsKhoaHoc'})
            if select:
                for option in select.find_all('option'):
                    val = option.get('value')
                    if val and val != "ALL":
                        _self.courses[val] = option.get_text().strip()
            return _self.courses
        except:
            return {}

    @st.cache_data(hash_funcs={"dat_utils.DatScraper": lambda _: None}, ttl=300)
    def search_student(_self, course_id="ALL", query="", course_name=None, retry=True):
        if not _self.is_logged_in:
            success, msg = _self.login()
            if not success: return None, msg

        try:
            search_data = {
                'submitGetHV': course_id,
                'DsKhoaHoc': course_id,
                'MaDK': query
            }
            if _self.courses:
                for cid, cname in _self.courses.items():
                    search_data[f'ListKhoaHoc[{cid}]'] = cname
            
            response = _self.session.post(_self.API_URL, data=search_data)
            
            if not _self.check_session(response.text):
                if retry:
                    _self.login()
                    return _self.search_student(course_id, query, course_name, retry=False)
                return None, "Session expired"

            return _self.parse_student_results(response.text, course_name), "Success"
        except Exception as e:
            return None, str(e)

    def parse_student_results(self, html, course_name=None):
        if not html: return []
        
        # DEBUG: Save ACTUAL HTML
        with open('debug_html.txt', 'w', encoding='utf-8') as f:
            f.write(html)
            
        tr_parts = re.split(r'(?i)<tr', html)
        results = []
        
        # Warning mapping
        warning_map = {} 
        try:
            finds = []
            for m in re.finditer(r'offset\s+(\d+)', html, re.IGNORECASE):
                finds.append(('warning', m.start(), m.group(1)))
            for m in re.finditer(r'(?i)<tr', html):
                finds.append(('row', m.start(), None))
            finds.sort(key=lambda x: x[1])
            last_id, tr_idx = None, 0
            for ft, fp, fv in finds:
                if ft == 'warning': last_id = fv
                elif ft == 'row':
                    if last_id: warning_map[tr_idx] = last_id
                    tr_idx += 1
        except: pass

        for i, part in enumerate(tr_parts[1:]):
            row_html = "<table><tr" + part + "</tr></table>"
            row_soup = BeautifulSoup(row_html, 'html.parser')
            row = row_soup.find('tr')
            if not row: continue
            cols = row.find_all('td')
            if len(cols) < 6: continue
            
            student_name = cols[5].get_text(strip=True) if len(cols) > 5 else "N/A"
            cccd = cols[3].get_text(strip=True) if len(cols) > 3 else "N/A"
            khoa_text = ""
            if i in warning_map:
                w_id = warning_map[i]
                if w_id in self.courses: khoa_text = self.courses[w_id]
            if not khoa_text or khoa_text == ".":
                raw_khoa = cols[4].get_text(strip=True)
                if raw_khoa and raw_khoa != ".": khoa_text = raw_khoa
            if not khoa_text or khoa_text == ".":
                col2_text = cols[2].get_text(strip=True)
                match = re.search(r'\((\d+)\)', col2_text)
                if match and match.group(1) in self.courses:
                    khoa_text = self.courses[match.group(1)]
            
            p_id = ""
            btn = cols[0].find('button', class_='LoadPhienSQL')
            if btn and btn.has_attr('value'): p_id = btn['value']
            
            img = None
            img_tag = row.find('img')
            if img_tag and img_tag.get('src', '').startswith('data:image'):
                img = img_tag['src']

            def clean(v):
                if not v: return "0"
                return v.get_text(strip=True)

            results.append({
                'Mã học viên': cols[2].get_text(strip=True).split()[0] if len(cols) > 2 else "N/A",
                'Họ và tên': student_name,
                'CCCD': cccd,
                'Mã khoá': khoa_text or "N/A",
                'Ngày sinh': cols[6].get_text(strip=True) if len(cols) > 6 else "N/A",
                'Tổng km': clean(cols[7]) if len(cols) > 7 else "0",
                'Tổng giờ': clean(cols[8]) if len(cols) > 8 else "0",
                'Đêm': clean(cols[9]) if len(cols) > 9 else "0",
                'STĐ': clean(cols[10]) if len(cols) > 10 else "0",
                'Hình ảnh_base64': img,
                'Phien_ID': p_id
            })
        return results

    def get_detailed_sessions(self, phien_id, timeout=10):
        if not self.is_logged_in: self.login()
        url = f"{self.BASE_URL}/view/LoadPhienSQL.php"
        headers = {
            "User-Agent": "Mozilla/5.0",
            "Referer": self.SEARCH_PAGE_URL,
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded"
        }
        try:
            resp = self.session.post(url, data={"IDHV": phien_id}, headers=headers, timeout=timeout)
            if resp.status_code == 200:
                soup = BeautifulSoup(resp.text, 'html.parser')
                table = soup.find('table', {'id': 'TablePhienHoc'})
                sessions = []
                if table and table.find('tbody'):
                    for row in table.find('tbody').find_all('tr'):
                        if any(c in row.get('class', []) for c in ['alert-success', 'alert-info']): continue
                        cs = row.find_all('td')
                        if len(cs) >= 7:
                            sessions.append({
                                'Tổng TG': cs[1].get_text().strip(),
                                'Tổng QĐ': cs[2].get_text().strip(),
                                'Thời Gian ĐN': cs[3].get_text().strip(),
                                'Thời Gian ĐX': cs[4].get_text().strip(),
                                'N/D': cs[5].get_text().strip(),
                                'TT': cs[6].get_text().strip()
                            })
                return pd.DataFrame(sessions), "Success"
            return pd.DataFrame(), f"Error {resp.status_code}"
        except Exception as e: return pd.DataFrame(), str(e)
