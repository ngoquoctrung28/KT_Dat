import sys
import os
import time
import concurrent.futures

sys.stdout.reconfigure(encoding='utf-8')
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Need to mock streamlit before importing ai_utils
import streamlit as st
class DummySessionState(dict):
    def __getattr__(self, name):
        return self.get(name, None)
    def __setattr__(self, name, value):
        self[name] = value

st.session_state = DummySessionState()
st.session_state.dat_logged_in = False

from dat_utils import DatScraper
from ai_utils import fetch_dat_for_student_bg

# Create one shared scraper
scraper = DatScraper()
success, msg = scraper.login()
if success:
    print("Đăng nhập thử nghiệm thành công.")
    st.session_state.dat_logged_in = True
    st.session_state.dat_scraper = scraper
else:
    print(f"Lỗi đăng nhập: {msg}")

scraper.get_courses()

# Test data with known CCCD and name
test_students = [
    {"cccd": "092186001224", "name": "Nguyễn Thị Diễm", "khoa": "B01K16", "dob": "05/01/1986"},
    {"cccd": "", "name": "Nguyễn Hoàng An", "khoa": "C1K15", "dob": "08/07/2000"},
    {"cccd": "091099015092", "name": "Nguyễn Thanh Toàn", "khoa": "B01K16", "dob": ""},
    {"cccd": "", "name": "Non Existent Person", "khoa": "ALL", "dob": ""}
]

def fetch_task(student):
    start = time.time()
    res, err = fetch_dat_for_student_bg(
        student["cccd"],
        student["name"],
        student["khoa"],
        student["dob"],
        scraper=scraper
    )
    end = time.time()
    return student["name"], res, err, (end - start)

print(f"Bắt đầu test đa luồng với {len(test_students)} học viên...")
t_start = time.time()

success_count = 0
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
    futures = [executor.submit(fetch_task, s) for s in test_students]
    
    for f in concurrent.futures.as_completed(futures):
        name, res, err, duration = f.result()
        print(f"\n[{name}] (Mất {duration:.2f}s)")
        if res:
            success_count += 1
            print(f"  Thành công! Mã HV: {res.get('Mã học viên')}, Tổng km: {res.get('Tổng km')}, Tổng giờ: {res.get('Tổng giờ')}")
        else:
            print(f"  Thất bại: {err}")

t_end = time.time()
print(f"\nHoàn thành {len(test_students)} yêu cầu trong {t_end - t_start:.2f}s (tỉ lệ thành công: {success_count}/{len(test_students)})")
