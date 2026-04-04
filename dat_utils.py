import requests
from bs4 import BeautifulSoup
import re
import json
import pandas as pd
import logging

# Disable logging to avoid Streamlit I/O errors
logging.disable(logging.CRITICAL)
logger = logging.getLogger(__name__)
logger.addHandler(logging.NullHandler())

class DatScraper:
    BASE_URL = "http://dat.taydo.store:55"
    LOGIN_URL = f"{BASE_URL}/index.php"
    SEARCH_PAGE_URL = f"{BASE_URL}/tim-kiem-hv-ct.php"
    API_URL = f"{BASE_URL}/getHvSoNhieu.php"

    def __init__(self, username="92005", password="@92005@"):
        self.username = username
        self.password = password
        self.session = requests.Session()
        self.is_logged_in = False
        self.courses = {} # ID: Name

    def login(self):
        """Performs login to the DAT website."""
        try:
            # 1. Initial GET to index.php to get session cookie
            logger.info(f"Accessing {self.LOGIN_URL}...")
            self.session = requests.Session() # Refresh session object on login
            self.session.get(self.LOGIN_URL)

            # 2. POST login credentials
            login_data = {
                'txtTaiKhoan': self.username,
                'txtMatKhau': self.password,
                'txtSubmit': 'Đăng Nhập'
            }
            logger.info("Submitting login credentials...")
            response = self.session.post(self.LOGIN_URL, data=login_data)

            if response.status_code == 200:
                # Basic check: if we are still on the login page (index.php) and it has the login form, login likely failed.
                logger.info("Checking access to search page...")
                search_page_resp = self.session.get(self.SEARCH_PAGE_URL)
                
                if "TRA CỨU KẾT QUẢ DAT" in search_page_resp.text:
                    self.is_logged_in = True
                    logger.info("Login successful.")
                    return True, "Login successful"
                else:
                    logger.error("Login failed: Redirected or content check failed.")
                    self.is_logged_in = False
                    return False, "Login failed: Incorrect credentials or server error"
            else:
                logger.error(f"Login failed: Status code {response.status_code}")
                self.is_logged_in = False
                return False, f"Server returned error code {response.status_code}"

        except Exception as e:
            logger.exception("Error during login")
            self.is_logged_in = False
            return False, str(e)

    def check_session(self, response_text):
        """Checks if the session is still active based on response content."""
        if not response_text:
            return False
        # If the response contains login form elements, session is likely expired
        if 'name="txtTaiKhoan"' in response_text and 'name="txtMatKhau"' in response_text:
            logger.warning("Session expired detected.")
            self.is_logged_in = False
            return False
        return True

    def extract_course_list_from_html(self, html):
        """Extract course list from HTML dropdown using .filter-option-inner-inner"""
        courses = []
        try:
            soup = BeautifulSoup(html, "html.parser")
            items = soup.select(".filter-option-inner-inner")
            
            for item in items:
                text = item.get_text(strip=True)
                if text and text not in courses and text != "Tất cả":
                    courses.append(text)
        except Exception as e:
            logger.error(f"Error extracting courses: {e}")
        return courses

    def extract_course_list_selenium(self):
        """Extract course list using Selenium for JS-rendered dropdown"""
        from selenium import webdriver
        from selenium.webdriver.common.by import By
        from selenium.webdriver.chrome.options import Options
        import time
        
        courses = []
        driver = None
        
        try:
            options = Options()
            options.add_argument("--headless=new")
            options.add_argument("--no-sandbox")
            options.add_argument("--disable-dev-shm-usage")
            options.add_argument("--disable-gpu")
            options.add_argument("--window-size=1920,1080")
            
            driver = webdriver.Chrome(options=options)
            driver.get(self.SEARCH_PAGE_URL)
            
            # Wait for page to load
            time.sleep(3)
            
            # Click dropdown to load options
            try:
                dropdown = driver.find_element(By.CLASS_NAME, "bootstrap-select")
                dropdown.click()
                time.sleep(1)
            except:
                pass
            
            # Extract values from rendered dropdown
            elements = driver.find_elements(
                By.CSS_SELECTOR,
                ".dropdown-menu.inner li span.text"
            )
            
            for el in elements:
                text = el.text.strip()
                if text and text != "Tất cả":
                    courses.append(text)
                    
        except Exception as e:
            logger.error(f"Selenium error: {e}")
        finally:
            if driver:
                driver.quit()
                
        return courses

    def get_courses(self):
        """Fetches the list of courses from the search page."""
        if not self.is_logged_in:
            success, msg = self.login()
            if not success:
                return {}

        try:
            response = self.session.get(self.SEARCH_PAGE_URL)
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Extract ListKhoaHoc from script
            script_match = re.search(r'const ListKhoaHoc = (\{.*?\});', response.text)
            if script_match:
                # Note: This is an object literal, not strictly JSON. 
                # For our purposes, we can parse the <option> tags instead which is safer.
                select = soup.find('select', {'id': 'DsKhoaHoc'})
                if select:
                    self.courses = {}
                    for option in select.find_all('option'):
                        val = option.get('value')
                        if val and val != "ALL":
                            self.courses[val] = option.get_text().strip()
                return self.courses
            else:
                logger.error("Could not find ListKhoaHoc script.")
                return {}
        except Exception as e:
            logger.exception("Error fetching courses")
            return {}

    def search_student(self, course_id="ALL", query="", course_name=None, retry=True):
        """Performs search for a student."""
        if not self.is_logged_in:
            success, msg = self.login()
            if not success:
                return None, msg

        try:
            search_data = {
                'submitGetHV': course_id,
                'DsKhoaHoc': course_id,
                'MaDK': query,
                'ListKhoaHoc': '[object Object]'
            }
            
            logger.info(f"Searching for student: {query} in course: {course_id}...")
            response = self.session.post(self.API_URL, data=search_data)
            
            # Check for session expiration
            if not self.check_session(response.text):
                if retry:
                    logger.info("Retrying search after re-login...")
                    success, msg = self.login()
                    if success:
                        return self.search_student(course_id, query, course_name, retry=False)
                    else:
                        return None, f"Session expired and re-login failed: {msg}"
                else:
                    return None, "Session expired and retry already attempted."

            if response.status_code == 200:
                # Parse course dropdown from response
                course_map = self.parse_course_dropdown(response.text)
                logger.info(f"Parsed course dropdown: {len(course_map)} courses")
                
                return self.parse_student_results(response.text, course_name, course_map), "Success"
            else:
                return None, f"Search failed: Status {response.status_code}"

        except Exception as e:
            logger.exception("Error during search")
            return None, str(e)

    def parse_course_dropdown(self, html):
        """Parse #DsKhoaHoc dropdown from HTML to get course mapping."""
        course_map = {}
        try:
            soup = BeautifulSoup(html, 'html.parser')
            select = soup.find('select', {'id': 'DsKhoaHoc'})
            if select:
                for option in select.find_all('option'):
                    val = option.get('value')
                    if val and val != "ALL":
                        course_map[val] = option.get_text().strip()
        except Exception as e:
            logger.error(f"Error parsing course dropdown: {e}")
        return course_map

    def get_course_name(self, course_map, course_id):
        """Lookup course name from mapping."""
        if course_id and course_id in course_map:
            return course_map[course_id]
        return ""

    def parse_student_results(self, html, course_name=None, course_map=None):
        """Parses the search result HTML into a list of dictionaries."""
        if not html or html.strip() == "":
            return []
        
        # DEBUG: Save raw HTML for inspection
        with open('debug_html.txt', 'w', encoding='utf-8') as f:
            f.write(html)  # Save entire HTML
        logger.info(f"Saved raw HTML to debug_html.txt, length: {len(html)}")

        soup = BeautifulSoup(html, 'html.parser')
        results = []
        
        # Also try to get course map from this HTML if not provided
        if not course_map:
            course_map = self.parse_course_dropdown(html)
        
        rows = soup.find_all('tr')
        for row in rows:
            cols = row.find_all('td')
            if len(cols) >= 11:
                # Based on target_page.html headers:
                # 0: Actions, 1: Image, 2: Ma HV, 3: CCCD, 4: Khoa, 5: Ten, 6: Nam Sinh, 7: Tong KM, 8: Tong Gio, 9: Dem, 10: STD
                
                # Extracting Khóa from col 4, but also checking span in col 2 as fallback
                id_cell_text = cols[2].get_text(separator=" ").strip()
                # Split and filter to get the first apparent ID which is usually in the format '92005-xxxxxxxxxxxxxxxxx'
                parts = [p.strip() for p in id_cell_text.split() if p.strip()]
                ma_hv = parts[0] if parts else ""
                
                # Extract course ID from hidden input or data attribute if available
                course_id_from_row = None
                # Try to find any data attribute containing course info
                for col in cols:
                    input_hidden = col.find('input', {'type': 'hidden'})
                    if input_hidden and input_hidden.get('value'):
                        val = input_hidden.get('value')
                        if val and val != "ALL" and val in course_map:
                            course_id_from_row = val
                            break
                
                # ==========================================
                # EXTRACT COURSE - Priority: cols[4] (cột 5)
                # ==========================================
                khoa_text = ""
                # 1. Try column 5 (index 4)
                if len(cols) > 4:
                    col4_text = cols[4].get_text(strip=True)
                    if col4_text and col4_text not in [".", "", "N/A"]:
                        khoa_text = col4_text
                        logger.info(f"Got course from cols[4]: {khoa_text[:30]}")
                
                # 2. Try span.coppyKiemDat with ktdat attribute in col 2
                if not khoa_text:
                    span_ktdat = cols[2].select_one('span.coppyKiemDat')
                    if span_ktdat and span_ktdat.get('ktdat'):
                        raw = span_ktdat.get('ktdat').strip()
                        # Often format: "B2-92005-231120. HẠNG B2 + ..."
                        match = re.search(r'HẠNG\s+([^+\n\.]+)', raw, re.IGNORECASE)
                        if match:
                            khoa_text = f"HẠNG {match.group(1).strip()}"
                        else:
                            first_line = raw.split('\n')[0].split('+')[0].strip().rstrip('.')
                            if first_line and first_line not in [".", ""]:
                                khoa_text = first_line
                        logger.info(f"Got course from ktdat: {khoa_text[:30]}")
                
                # 3. Fallback: Search all columns for keywords
                if not khoa_text:
                    for c in cols:
                        txt = c.get_text(strip=True)
                        if "HẠNG" in txt.upper() or "KHOÁ" in txt.upper():
                            khoa_text = txt
                            logger.info(f"Got course from keyword search: {khoa_text[:30]}")
                            break
                
                # 4. Fallback: Use course_map if we can identify the ID
                if not khoa_text and course_map:
                    # Search if any key in course_map is in the row HTML
                    for cid, cname in course_map.items():
                        if cid in str(row):
                            khoa_text = cname
                            logger.info(f"Got course from map matching: {khoa_text[:30]}")
                            break

                # Fallback 4: Use provided course_name parameter
                if not khoa_text and course_name and "TẤT CẢ" not in course_name.upper() and course_name != "ALL":
                    khoa_text = course_name

                # DEBUG: Log khoa_text extraction
                student_name_debug = cols[5].get_text(strip=True) if len(cols) > 5 else "Unknown"
                if not khoa_text:
                    logger.warning(f"Failed to extract course for {student_name_debug} from HTML.")
                else:
                    logger.info(f"khoa_text final for {student_name_debug}: '{khoa_text[:40]}'")

                phien_id = ""
                btn_phien = cols[0].find('button', class_='LoadPhienSQL')
                if btn_phien and btn_phien.has_attr('value'):
                    phien_id = btn_phien['value']

                # Debug: Check entire row HTML for any image reference
                row_html_full = str(row)
                has_img = 'data:image' in row_html_full or '<img' in row_html_full.lower()
                
                # DEBUG: Check cols[1] specifically (Image column)
                col1_html = str(cols[1]) if len(cols) > 1 else ""
                col1_has_data = 'data:image' in col1_html
                
                # Debug: Check all columns for images
                all_img_html = []
                base64_img = None
                
                # Use regex to find base64 in COL1 specifically first
                col1_matches = re.findall(r'<img[^>]+src=["\'](data:image/[^;"\']+;base64,[^"\'\s>]+)["\']', col1_html, re.IGNORECASE)
                if col1_matches:
                    base64_img = col1_matches[0]
                    logger.info(f"Found base64 in COL1 via regex: {base64_img[:50]}...")
                
                # Also check entire row
                if not base64_img:
                    row_matches = re.findall(r'data:image/[^;"\']+;base64,[^"\'\s>]+', row_html_full)
                    if row_matches:
                        base64_img = row_matches[0]
                        logger.info(f"Found base64 in full row: {base64_img[:50]}...")
                
                if not all_img_html:
                    logger.info(f"Row has {len(cols)} cols but NO img found. Row has_img flag: {has_img}")
                    if has_img:
                        # Log a snippet of the row HTML around 'data:image'
                        idx = row_html_full.find('data:image')
                        if idx > 0:
                            logger.info(f"data:image found at pos {idx}: {row_html_full[idx:idx+200]}")
                else:
                    logger.info(f"Found img patterns: {all_img_html}")

                # Extract image - try multiple locations
                img_url = ""
                img_data = base64_img
                full_img_html = ""
                
                # Try cols[1] first (Image column)
                img_tag = cols[1].find('img') if len(cols) > 1 else None
                if not img_tag and len(cols) > 2:
                    img_tag = cols[2].find('img')
                if not img_tag:
                    for col in cols[:6]:
                        img_tag = col.find('img')
                        if img_tag:
                            break
                
                if img_tag:
                    img_src = img_tag.get('src', '') or ''
                    data_src = img_tag.get('data-src', '') or ''
                    
                    # Check for base64 image first
                    if img_src.startswith('data:image'):
                        img_data = img_src
                        logger.info(f"Found base64 image in src")
                    elif data_src.startswith('data:image'):
                        img_data = data_src
                        logger.info(f"Found base64 image in data-src")
                    else:
                        # Regular URL
                        actual_src = data_src if data_src else img_src
                        if actual_src:
                            if actual_src.startswith('/'):
                                img_url = f"{self.BASE_URL}{actual_src}"
                            elif actual_src.startswith('http'):
                                img_url = actual_src
                            else:
                                img_url = f"{self.BASE_URL}/{actual_src}"
                            logger.info(f"Found image URL: {img_url}")

                # Debug: Save raw HTML of all columns for debugging
                cols_html = []
                for i, col in enumerate(cols[:6]):
                    col_str = str(col)
                    cols_html.append(f"COL{i}:{col_str[:600]}")
                    # Check col1 specifically
                    if i == 1 and not base64_img:
                        col1_regex = re.findall(r'src=["\'](data:image[^"\']+)["\']', col_str, re.IGNORECASE)
                        if col1_regex:
                            base64_img = col1_regex[0]
                
                # Helper to clean numeric values - keep original format
                def clean_numeric(text):
                    if not text:
                        return "0"
                    text = str(text).strip()
                    # Remove any HTML tags
                    text = re.sub(r'<[^>]+>', '', text)
                    return text if text else "0"

                student = {
                    'Mã học viên': ma_hv,
                    'CCCD': cols[3].get_text().strip() if len(cols) > 3 else "",
                    'Mã khoá': khoa_text,
                    'Họ và tên': cols[5].get_text().strip() if len(cols) > 5 else "",
                    'Ngày sinh': cols[6].get_text().strip() if len(cols) > 6 else "",
                    'Tổng km': clean_numeric(cols[7].get_text()) if len(cols) > 7 else "0",
                    'Tổng giờ': clean_numeric(cols[8].get_text()) if len(cols) > 8 else "0",
                    'Đêm': clean_numeric(cols[9].get_text()) if len(cols) > 9 else "0",
                    'STĐ': cols[10].get_text().strip() if len(cols) > 10 else "",
                    'Phien_ID': phien_id,
                    'Hình ảnh': img_url,
                    'Hình ảnh_base64': img_data,
                    'Hình ảnh_HTML': full_img_html,
                    'Debug_img_tags': all_img_html[:3],
                    'Debug_cols_HTML': cols_html  # Raw HTML for debug
                }
                results.append(student)
        
        
        return results

    def get_detailed_sessions(self, phien_id, timeout=10):
        """Fetches and parses detailed sessions from LoadPhienSQL."""
        if not self.is_logged_in:
            success, msg = self.login()
            if not success:
                return pd.DataFrame(), msg

        url = f"{self.BASE_URL}/view/LoadPhienSQL.php"
        data = {"IDHV": phien_id}
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Referer": f"{self.BASE_URL}/tim-kiem-hv-ct.php",
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
        }

        try:
            logger.info(f"Fetching detailed sessions for IDHV: {phien_id}")
            response = self.session.post(url, data=data, headers=headers, timeout=timeout)
            
            # Check for session expiration
            if not self.check_session(response.text):
                logger.info("Session expired while fetching details, re-logging in...")
                success, msg = self.login()
                if success:
                    return self.get_detailed_sessions(phien_id, timeout)
                else:
                    return pd.DataFrame(), "Session expired and re-login failed"
            
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                table = soup.find('table', {'id': 'TablePhienHoc'})
                
                if not table:
                    return pd.DataFrame(), "Không tìm thấy bảng dữ liệu phiên học"
                
                # Parse table
                sessions = []
                tbody = table.find('tbody')
                if tbody:
                    rows = tbody.find_all('tr')
                    for row in rows:
                        if 'alert-success' in row.get('class', []) or 'alert-info' in row.get('class', []):
                            continue # Skip summary rows
                            
                        cols = row.find_all('td')
                        if len(cols) >= 7:
                            session_data = {
                                'Tổng TG': cols[1].get_text().strip(),
                                'Tổng QĐ': cols[2].get_text().strip(),
                                'Thời Gian ĐN': cols[3].get_text().strip(),
                                'Thời Gian ĐX': cols[4].get_text().strip(),
                                'N/D': cols[5].get_text().strip(),
                                'TT': cols[6].get_text().strip()
                            }
                            sessions.append(session_data)
                            
                df = pd.DataFrame(sessions)
                return df, "Success"
            else:
                return pd.DataFrame(), f"Request failed with status {response.status_code}"
                
        except Exception as e:
            logger.exception("Error fetching detailed sessions")
            return pd.DataFrame(), str(e)

if __name__ == "__main__":
    # Quick test
    scraper = DatScraper()
    success, msg = scraper.login()
    print(f"Login: {success}, {msg}")
    if success:
        courses = scraper.get_courses()
        print(f"Found {len(courses)} courses")
        # Search for test CCCD
        results, msg = scraper.search_student("ALL", "92206004072")
        print(f"Search Results: {len(results)} items")
        if results:
            print(results[0])
