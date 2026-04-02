import sys
import os
import time
from unittest.mock import MagicMock
import concurrent.futures

# Set working directory to project root
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Mock streamlit before importing app modules
import streamlit as st
st.session_state = {}
st.progress = MagicMock()
st.empty = MagicMock()
st.expander = MagicMock()
st.warning = MagicMock()

# Mock components that expander returns
mock_expander = MagicMock()
st.expander.return_value = mock_expander
st.empty.return_value = mock_expander

# Mock secrets
st.secrets = {}

# Import the refactored function
from app import run_full_dat_lookup
from dat_utils import DatScraper

# Prepare sample data
# We add a few known students to the mock session_state
sample_students = [
    {
        'STT': 1,
        'Họ và tên': 'Nguyễn Hoàng An',
        'CCCD': '',
        'Khóa': 'C1k15',
        'Ngày sinh': '08/07/2000',
        'Tổng km': '0',
        'Tổng giờ': '0'
    },
    {
        'STT': 2,
        'Họ và tên': 'Nguyễn Thị Diễm',
        'CCCD': '092186001224',
        'Khóa': 'B01K16',
        'Ngày sinh': '05/01/1986',
        'Tổng km': '0',
        'Tổng giờ': '0'
    },
    {
        'STT': 3,
        'Họ và tên': 'Phạm Trọng Đạt',
        'CCCD': '',
        'Khóa': 'B2k16', # Invalid intentionally to check not found
        'Ngày sinh': '',
        'Tổng km': '0',
        'Tổng giờ': '0'
    },
    {
        'STT': 4,
        'Họ và tên': 'Lê Văn Luyện',
        'CCCD': '',
        'Khóa': 'C1K15',
        'Ngày sinh': '',
        'Tổng km': '0',
        'Tổng giờ': '0'
    },
    {
        'STT': 5,
        'Họ và tên': 'Nguyễn Văn A',
        'CCCD': '011234567890',
        'Khóa': 'B01K16',
        'Ngày sinh': '01/01/1990',
        'Tổng km': '0',
        'Tổng giờ': '0'
    }
]

st.session_state['dat_table'] = sample_students
st.session_state['dat_logged_in'] = False
st.session_state['dat_scraper'] = DatScraper()

# Import the save function to mock it so we don't overwrite anything real
import data_manager
data_manager.save_dat_table = MagicMock()

if __name__ == "__main__":
    print("Bắt đầu kiểm tra tốc độ và độ chính xác của ThreadPoolExecutor...")
    start_time = time.time()
    
    updated, skipped = run_full_dat_lookup(only_missing=False)
    
    end_time = time.time()
    
    print(f"\n--- KẾT QUẢ ---")
    print(f"Thời gian chạy: {end_time - start_time:.2f} giây")
    print(f"Số lượng cập nhật thành công: {updated}")
    print(f"Số lượng bỏ qua: {skipped}")
    
    print("\n--- CHI TIẾT DỮ LIỆU ---")
    for s in st.session_state['dat_table']:
        print(f"[{s['STT']}] {s['Họ và tên']} - Khóa: {s.get('Khóa', '')} - {s.get('Mã khoá', '')}")
        print(f"    Mã HV: {s.get('Mã học viên', '')} | CCCD: {s.get('CCCD', '')}")
        print(f"    Tổng km: {s.get('Tổng km', '')} | Tổng giờ: {s.get('Tổng giờ', '')} | Đêm: {s.get('Đêm', '')}")
        print(f"    Trạng thái: {s.get('Trạng thái', '')}\n")
    
    # Check if execution time is less than sequential (which would take at least 5 * 0.8s + requests time ~ >5s)
    # If the executor works, it should print out very quickly.
