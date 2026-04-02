"""
selenium_image_fetcher.py

Module to fetch student images from DAT website using Selenium.
This complements the existing requests-based scraping without replacing it.
"""

import os
import re
import time
import base64
from io import BytesIO
from typing import Optional, Union, List

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from PIL import Image

import streamlit as st


class SeleniumImageFetcher:
    """
    Selenium-based image fetcher for DAT website.
    Uses headless Chrome to load pages and extract dynamically loaded images.
    """
    
    def __init__(self, base_url: str = "http://dat.taydo.store:55"):
        self.base_url = base_url
        self.driver = None
        self._init_driver()
    
    def _init_driver(self):
        """Initialize headless Chrome driver."""
        chrome_options = Options()
        chrome_options.add_argument("--headless")
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")
        
        try:
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
        except Exception as e:
            print(f"Error initializing Chrome driver: {e}")
            self.driver = None
    
    def login(self, username: str = "92005", password: str = "@92005@") -> bool:
        """Login to DAT website using Selenium."""
        if not self.driver:
            return False
        
        try:
            # Navigate to login page
            self.driver.get(f"{self.base_url}/index.php")
            
            # Wait for login form
            wait = WebDriverWait(self.driver, 10)
            username_field = wait.until(EC.presence_of_element_located((By.NAME, "txtTaiKhoan")))
            password_field = self.driver.find_element(By.NAME, "txtMatKhau")
            
            # Fill credentials
            username_field.clear()
            username_field.send_keys(username)
            password_field.clear()
            password_field.send_keys(password)
            
            # Submit login
            submit_btn = self.driver.find_element(By.NAME, "txtSubmit")
            submit_btn.click()
            
            # Wait for redirect
            time.sleep(2)
            
            # Check if login successful
            return "TRA CỨU KẾT QUẢ DAT" in self.driver.page_source
            
        except Exception as e:
            print(f"Login error: {e}")
            return False
    
    def fetch_student_image(self, student_id: str, course_id: str = "ALL") -> Optional[Union[str, bytes]]:
        """
        Fetch student image by navigating to search page and extracting image.
        
        Args:
            student_id: Student ID (e.g., "079202000123")
            course_id: Course ID (default "ALL" for all courses)
            
        Returns:
            base64 image string or bytes, None if not found
        """
        if not self.driver:
            return None
        
        try:
            # Navigate to search page
            self.driver.get(f"{self.base_url}/tim-kiem-hv-ct.php")
            time.sleep(1)
            
            # Fill search form
            wait = WebDriverWait(self.driver, 10)
            
            # Select course
            course_select = wait.until(EC.presence_of_element_located((By.ID, "DsKhoaHoc")))
            course_select.send_keys(course_id)
            
            # Enter student ID
            search_input = self.driver.find_element(By.ID, "MaDK")
            search_input.clear()
            search_input.send_keys(student_id)
            
            # Submit search
            submit_btn = self.driver.find_element(By.ID, "submitGetHV")
            submit_btn.click()
            
            # Wait for results to load
            time.sleep(2)
            
            # Look for image in results table
            # DAT website shows image in column 1 (second column)
            try:
                # Wait for table to appear
                wait.until(EC.presence_of_element_located((By.TAG_NAME, "table")))
                
                # Find all rows
                rows = self.driver.find_elements(By.CSS_SELECTOR, "table tr")
                
                for row in rows:
                    try:
                        # Find img tag in the row
                        img = row.find_element(By.CSS_SELECTOR, "img")
                        if img:
                            src = img.get_attribute("src")
                            if src and src.startswith("data:image"):
                                # Extract base64 data
                                return src  # Return full data:image;base64,xxx string
                            elif src and (src.endswith(".jpg") or src.endswith(".png")):
                                # Download image from URL
                                return self._download_image(src)
                    except:
                        continue
                        
            except Exception as e:
                print(f"Error finding image: {e}")
                
            return None
            
        except Exception as e:
            print(f"Fetch error: {e}")
            return None
    
    def fetch_student_data_with_selenium(self, student_id: str, course_id: str = "ALL") -> List:
        """
        Fetch complete student data from dynamically loaded table using Selenium.
        Waits for table content to load before parsing.
        
        Returns:
            List of student dictionaries with all fields including course from col 5
        """
        if not self.driver:
            return []
        
        try:
            # Navigate to search page
            self.driver.get(f"{self.base_url}/tim-kiem-hv-ct.php")
            time.sleep(1)
            
            wait = WebDriverWait(self.driver, 10)
            
            # Select course
            course_select = wait.until(EC.presence_of_element_located((By.ID, "DsKhoaHoc")))
            course_select.send_keys(course_id)
            
            # Enter student ID
            search_input = self.driver.find_element(By.ID, "MaDK")
            search_input.clear()
            search_input.send_keys(student_id)
            
            # Submit search
            submit_btn = self.driver.find_element(By.ID, "submitGetHV")
            submit_btn.click()
            
            # Wait for table rows to appear (dynamic content)
            # Wait for at least one row with id starting with "del"
            wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "tr[id^='del']")))
            time.sleep(1)  # Additional wait for all content to load
            
            # Find all rows with id starting with "del"
            rows = self.driver.find_elements(By.CSS_SELECTOR, "tr[id^='del']")
            
            students = []
            for row in rows:
                try:
                    # Get all td cells in this row
                    tds = row.find_elements(By.TAG_NAME, "td")
                    if len(tds) >= 11:
                        # Extract data from each column
                        student = {
                            'Mã học viên': tds[2].text.strip() if len(tds) > 2 else "",
                            'CCCD': tds[3].text.strip() if len(tds) > 3 else "",
                            'Mã khoá': tds[4].text.strip() if len(tds) > 4 else "",  # Column 5
                            'Họ và tên': tds[5].text.strip() if len(tds) > 5 else "",
                            'Ngày sinh': tds[6].text.strip() if len(tds) > 6 else "",
                            'Tổng km': tds[7].text.strip().split()[0] if len(tds) > 7 else "0",
                            'Tổng giờ': tds[8].text.strip().split()[0] if len(tds) > 8 else "0",
                            'Đêm': tds[9].text.strip().split()[0] if len(tds) > 9 else "0",
                            'STĐ': tds[10].text.strip() if len(tds) > 10 else "",
                        }
                        
                        # Try to get image
                        try:
                            img = tds[1].find_element(By.TAG_NAME, "img")
                            src = img.get_attribute("src")
                            if src and src.startswith("data:image"):
                                student['Hình ảnh_base64'] = src
                            else:
                                student['Hình ảnh'] = src
                        except:
                            student['Hình ảnh'] = ""
                            student['Hình ảnh_base64'] = ""
                        
                        students.append(student)
                        
                except Exception as e:
                    print(f"Error parsing row: {e}")
                    continue
            
            return students
            
        except Exception as e:
            print(f"Fetch student data error: {e}")
            return []
    
    def _download_image(self, url: str) -> Optional[bytes]:
        """Download image from URL and return as bytes."""
        import requests
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                return response.content
        except:
            pass
        return None
    
    def get_course_column(self, student_id: str, course_id: str = "ALL") -> str:
        """
        Robust helper to fetch course column (td:nth-child(5)) using Selenium.
        Handles iframes, waits for dynamic rendering, uses multiple extraction methods.
        Returns course text or empty string.
        """
        if not self.driver:
            return ""
        
        try:
            # Navigate to search page
            self.driver.get(f"{self.base_url}/tim-kiem-hv-ct.php")
            time.sleep(1)
            
            wait = WebDriverWait(self.driver, 15)
            
            # Select course dropdown
            course_select = wait.until(EC.presence_of_element_located((By.ID, "DsKhoaHoc")))
            course_select.send_keys(course_id)
            
            # Enter student ID
            search_input = self.driver.find_element(By.ID, "MaDK")
            search_input.clear()
            search_input.send_keys(student_id)
            
            # Submit search
            submit_btn = self.driver.find_element(By.ID, "submitGetHV")
            submit_btn.click()
            
            # Wait for table rows
            wait.until(EC.presence_of_all_elements_located((By.CSS_SELECTOR, "tr[id^='del']")))
            time.sleep(2)
            
            # Check for iframes and switch if needed
            iframes = self.driver.find_elements(By.TAG_NAME, "iframe")
            original_window = self.driver.current_window_handle
            
            contexts_to_try = [self.driver]  # Default context
            
            for iframe in iframes:
                try:
                    contexts_to_try.append(iframe)
                except:
                    pass
            
            # Try each context
            for context in contexts_to_try:
                try:
                    if context != self.driver:
                        self.driver.switch_to.frame(context)
                    
                    # Method 1: Direct element extraction
                    rows = self.driver.find_elements(By.CSS_SELECTOR, "tr[id^='del']")
                    
                    for row in rows:
                        try:
                            course_td = row.find_element(By.CSS_SELECTOR, "td:nth-child(5)")
                            
                            # Try multiple extraction methods
                            course_text = None
                            
                            # Method 1a: .text property
                            text_val = course_td.text.strip()
                            if text_val and text_val != "." and len(text_val) > 2:
                                course_text = text_val
                            
                            # Method 1b: get_attribute("innerText")
                            if not course_text:
                                inner_text = course_td.get_attribute("innerText")
                                if inner_text:
                                    inner_text = inner_text.strip()
                                    if inner_text and inner_text != "." and len(inner_text) > 2:
                                        course_text = inner_text
                            
                            # Method 1c: get_attribute("textContent")
                            if not course_text:
                                text_content = course_td.get_attribute("textContent")
                                if text_content:
                                    text_content = text_content.strip()
                                    if text_content and text_content != "." and len(text_content) > 2:
                                        course_text = text_content
                            
                            # Method 1d: innerHTML with tag stripping
                            if not course_text:
                                inner_html = course_td.get_attribute("innerHTML")
                                if inner_html:
                                    inner_html = inner_html.replace("<br>", " ").replace("<br/>", " ")
                                    import re
                                    inner_html = re.sub(r'<[^>]+>', '', inner_html).strip()
                                    if inner_html and inner_html != "." and len(inner_html) > 2:
                                        course_text = inner_html
                            
                            if course_text:
                                # Switch back to default if we were in iframe
                                if context != self.driver:
                                    self.driver.switch_to.default_content()
                                return course_text
                                
                        except Exception:
                            continue
                    
                    # Method 2: JavaScript execution in this context
                    try:
                        js_script = """
                        return Array.from(
                            document.querySelectorAll('tr[id^="del"] td:nth-child(5)')
                        ).map(el => el.innerText || el.textContent).filter(text => text && text.trim() !== '.');
                        """
                        js_results = self.driver.execute_script(js_script)
                        
                        if js_results and len(js_results) > 0:
                            for course_text in js_results:
                                course_text = course_text.strip() if course_text else ""
                                if course_text and course_text != "." and len(course_text) > 2:
                                    # Switch back to default if we were in iframe
                                    if context != self.driver:
                                        self.driver.switch_to.default_content()
                                    return course_text
                    except Exception:
                        pass
                    
                    # Switch back to default content before trying next iframe
                    if context != self.driver:
                        self.driver.switch_to.default_content()
                        
                except Exception:
                    # Ensure we switch back even on error
                    try:
                        self.driver.switch_to.default_content()
                    except:
                        pass
                    continue
            
            return ""
            
        except Exception:
            return ""

    def get_course_list(self) -> List[dict]:
        """
        Fetch all courses from the DsKhoaHoc dropdown using JavaScript.
        Returns list of course dicts with 'id' and 'name'.
        """
        if not self.driver:
            return []
        
        try:
            self.driver.get(f"{self.base_url}/tim-kiem-hv-ct.php")
            time.sleep(1)
            
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.presence_of_element_located((By.ID, "DsKhoaHoc")))
            
            # JavaScript to extract course options
            js_script = """
            const select = document.getElementById('DsKhoaHoc');
            if (!select) return [];
            return Array.from(select.options).map(opt => ({
                id: opt.value,
                name: opt.text.trim()
            })).filter(opt => opt.id && opt.id !== '');
            """
            
            courses = self.driver.execute_script(js_script)
            
            if courses and len(courses) > 0:
                return courses
            
            return []
            
        except Exception:
            return []

    def close(self):
        """Close browser and cleanup."""
        if self.driver:
            self.driver.quit()
            self.driver = None
    
    def __del__(self):
        """Destructor to ensure cleanup."""
        self.close()


# Streamlit caching for singleton pattern
@st.cache_resource
def get_image_fetcher() -> SeleniumImageFetcher:
    """Get or create singleton image fetcher instance."""
    return SeleniumImageFetcher()


def get_student_image_selenium(student_id: str, course_id: str = "ALL", 
                                username: str = "92005", password: str = "@92005@") -> Optional[Union[str, bytes]]:
    """
    Main function to fetch student image using Selenium.
    This is called from Streamlit app.
    
    Args:
        student_id: Student CCCD or ID
        course_id: Course filter (default ALL)
        username: DAT login username
        password: DAT login password
        
    Returns:
        Image data as base64 string or bytes, None if failed
    """
    fetcher = get_image_fetcher()
    
    # Ensure logged in
    if not fetcher.login(username, password):
        return None
    
    # Fetch image
    return fetcher.fetch_student_image(student_id, course_id)


def get_student_data_selenium(student_id: str, course_id: str = "ALL",
                                username: str = "92005", password: str = "@92005@") -> List:
    """
    Fetch complete student data using Selenium with dynamic table waiting.
    This ensures all content is loaded before parsing.
    
    Returns:
        List of student dictionaries with all fields including course
    """
    fetcher = get_image_fetcher()
    
    # Ensure logged in
    if not fetcher.login(username, password):
        return []
    
    # Fetch student data with Selenium
    return fetcher.fetch_student_data_with_selenium(student_id, course_id)


def get_course_selenium(student_id: str, course_id: str = "ALL",
                         username: str = "92005", password: str = "@92005@") -> str:
    """
    Fetch course column using Selenium with caching.
    Returns course text or empty string.
    """
    fetcher = get_image_fetcher()
    
    # Ensure logged in
    if not fetcher.login(username, password):
        return ""
    
    # Get course
    return fetcher.get_course_column(student_id, course_id)


def get_courses_selenium(username: str = "92005", password: str = "@92005@") -> List[dict]:
    """
    Fetch all courses from the DAT website using Selenium.
    Returns list of course dicts with 'id' and 'name'.
    """
    fetcher = get_image_fetcher()
    
    # Ensure logged in
    if not fetcher.login(username, password):
        return []
    
    # Get course list
    return fetcher.get_course_list()


def display_student_image_selenium(student_id: str, course_id: str = "ALL",
                                    username: str = "92005", password: str = "@92005@"):
    """
    Streamlit helper to fetch and display student image.
    
    Usage in Streamlit:
        from selenium_image_fetcher import display_student_image_selenium
        display_student_image_selenium("079202000123")
    """
    with st.spinner("🔄 Đang tải ảnh..."):
        image_data = get_student_image_selenium(student_id, course_id, username, password)
    
    if image_data:
        if isinstance(image_data, str) and image_data.startswith("data:image"):
            # Display base64 image
            st.image(image_data, width=200)
        elif isinstance(image_data, bytes):
            # Display bytes
            st.image(image_data, width=200)
        else:
            st.info("📷 Không thể hiển thị ảnh")
    else:
        st.info("📷 Không tìm thấy ảnh")


if __name__ == "__main__":
    # Test the module
    print("Testing SeleniumImageFetcher...")
    fetcher = SeleniumImageFetcher()
    
    if fetcher.login():
        print("Login successful")
        # Test with a student ID
        result = fetcher.fetch_student_image("079202000123")
        if result:
            print(f"Image found: {len(str(result))} chars")
        else:
            print("Image not found")
    else:
        print("Login failed")
    
    fetcher.close()
