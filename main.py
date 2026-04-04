# -*- coding: utf-8 -*-
"""
MAIN.PY - Unified Streamlit Application
File này chứa code từ app.py và app_dat.py
Phân quyền: admin -> run_admin_app(), user -> run_user_app()
"""

# Force UTF-8 for stdout/stderr
import sys
import io
try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8")
except:
    pass

import streamlit as st
import pandas as pd
import os
from io import BytesIO
from datetime import datetime
import json
import time
import hashlib
import uuid
import base64
from PIL import Image
from bs4 import BeautifulSoup

# ============================================
# IMPORTS FROM APP.PY MODULES
# ============================================
from styles import apply_custom_styles
from config_utils import init_session_state as init_config_session, setup_page_config
from data_manager import (
    save_student_table, save_dat_table, save_lt_table, save_cabin_table,
    save_dat_table_1, save_dat_table_2, save_lt_table_2, save_cabin_table_2,
    load_dat_table, load_lt_table, load_cabin_table,
    load_dat_table_1, load_dat_table_2, load_lt_table_2, load_cabin_table_2,
    load_from_data_xlsx,
    save_combined_excel, cleanup_duplicates_in_data_xlsx, delete_saved_file,
    save_file_to_disk, load_excel_file, combine_dataframes,
    check_and_auto_sync, save_dat_excel_file, load_dat_excel_info,
    get_saved_dat_excel_path, save_combined_df, save_exported_data,
    load_student_table, load_latest_combined_df,
    UPLOADED_FILES_DIR, BACKUP_DIR, 
    STUDENT_TABLE_FILE, DAT_TABLE_FILE, LT_TABLE_FILE, CABIN_TABLE_FILE,
    DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE
)
from excel_processor import (
    check_trang_thai_dat, 
    normalize_cccd, compare_cccd, normalize_date, 
    map_khoa_from_dat_to_sheet1, match_dat_record, is_valid_excel_file,
    export_to_excel, export_to_csv, normalize_file_name,
    export_combined_report_excel
)
from ai_utils import (
    get_openai_client, normalize_name, normalize_name_with_ai,
    fuzzy_match_names_with_ai, optimize_sync_with_ai,
    is_dat_row_matched_with_sheet1, fetch_dat_for_student_bg,
    capitalize_words, check_duplicate_student, check_khoa_exists,
    find_student_info_by_file, map_column_names, get_value_from_row,
    deduplicate_dat_table, deduplicate_student_table, find_all_student_info_by_file
)
from ui_components import show_header, show_stats_card, show_footer, paginate_dataframe
from dat_utils import DatScraper
import concurrent.futures
import plotly.express as px
import plotly.graph_objects as go
import zipfile
import re
from functools import lru_cache

# ============================================
# BASE64 IMAGE EXTRACTOR FROM HTML
# ============================================

def extract_base64_from_html(html):
    """Extract base64 image data from HTML <img> tag"""
    if not html:
        return None
    
    try:
        soup = BeautifulSoup(str(html), "html.parser")
        img = soup.find("img")
        if img and img.get("src"):
            src = img.get("src")
            if "base64" in src:
                return src
    except Exception:
        return None
    
    return None

def find_image_in_row(row):
    """Search entire row for base64 image data"""
    for col_name, col_value in row.items():
        if isinstance(col_value, str) and "data:image" in col_value:
            return col_value
        base64_img = extract_base64_from_html(col_value)
        if base64_img:
            return base64_img
    return None

def decode_base64_image(base64_string):
    """Decode base64 image string to PIL Image object"""
    if not base64_string or not isinstance(base64_string, str):
        return None
    
    try:
        if "," in base64_string:
            base64_string = base64_string.split(",")[1]
        img_bytes = base64.b64decode(base64_string)
        return Image.open(BytesIO(img_bytes))
    except Exception:
        return None

# ============================================
# CSS FONT Arial
# ============================================
st.markdown("""
<style>
html, body, [class*="css"] {
    font-family: Arial, sans-serif;
}
</style>
""", unsafe_allow_html=True)

# ============================================
# SESSION STATE & AUTHENTICATION
# ============================================

def init_session_state():
    """Khởi tạo session state chung"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'role' not in st.session_state:
        st.session_state.role = None
    if 'user' not in st.session_state:
        st.session_state.user = None
    if 'login_time' not in st.session_state:
        st.session_state.login_time = None
    if 'last_activity' not in st.session_state:
        st.session_state.last_activity = None
    # Admin session state
    if 'dataframes' not in st.session_state:
        st.session_state.dataframes = {}
    if 'combined_df' not in st.session_state:
        st.session_state.combined_df = None
    if 'student_table' not in st.session_state:
        st.session_state.student_table = []
    if 'dat_table' not in st.session_state:
        st.session_state.dat_table = []
    if 'lt_table' not in st.session_state:
        st.session_state.lt_table = []
    if 'cabin_table' not in st.session_state:
        st.session_state.cabin_table = []
    if 'report_dat_1' not in st.session_state:
        st.session_state.report_dat_1 = []
    if 'report_lt_1' not in st.session_state:
        st.session_state.report_lt_1 = []
    if 'report_cabin_1' not in st.session_state:
        st.session_state.report_cabin_1 = []
    if 'dat_table_2' not in st.session_state:
        st.session_state.dat_table_2 = []
    if 'lt_table_2' not in st.session_state:
        st.session_state.lt_table_2 = []
    if 'cabin_table_2' not in st.session_state:
        st.session_state.cabin_table_2 = []
    if 'final_exam_names' not in st.session_state:
        st.session_state.final_exam_names = ""
    if 'sync_config' not in st.session_state:
        st.session_state.sync_config = {
            'sync_enabled': False,
            'remote_url': '',
            'local_url': '',
            'auto_sync_interval': 600,
            'last_sync': None,
            'last_auto_sync_time': None,
            'auto_sync_sheet1_to_sheet2': True  # Mặc định bật auto sync
        }
    # Ensure auto_sync_sheet1_to_sheet2 exists even if sync_config was created before
    if 'auto_sync_sheet1_to_sheet2' not in st.session_state.sync_config:
        st.session_state.sync_config['auto_sync_sheet1_to_sheet2'] = True
    
    # Store previous student table state for detecting changes
    if 'prev_student_table_count' not in st.session_state:
        st.session_state.prev_student_table_count = len(st.session_state.get('student_table', []))

def check_login(username, password):
    """Kiểm tra đăng nhập và trả về role"""
    if username == "admin92005" and password == "@92005@":
        return "admin"
    return "user"

def logout():
    """Đăng xuất"""
    st.session_state.authenticated = False
    st.session_state.role = None
    st.session_state.user = None
    st.session_state.login_time = None
    st.session_state.last_activity = None

def show_login_page():
    """Hiển thị trang đăng nhập"""
    if 'login_form_counter' not in st.session_state:
        st.session_state.login_form_counter = 0
    form_key = f"login_form_{st.session_state.login_form_counter}"
    
    st.markdown("""
    <div style="background: linear-gradient(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);
                padding: 2rem; border-radius: 16px; margin: 2rem auto; max-width: 400px;">
        <div style="text-align: center; margin-bottom: 1.5rem;">
            <div style="font-size: 3rem; margin-bottom: 0.5rem;">🔐</div>
            <h2 style="color: #e2e8f0; margin: 0;">Đăng nhập hệ thống</h2>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        with st.form(form_key):
            username = st.text_input("👤 Tài khoản", placeholder="Nhập tài khoản")
            password = st.text_input("🔑 Mật khẩu", type="password", placeholder="Nhập mật khẩu")
            submitted = st.form_submit_button("🔓 Đăng nhập", use_container_width=True, type="primary")
            
            if submitted:
                role = check_login(username, password)
                if role:
                    st.session_state.authenticated = True
                    st.session_state.role = role
                    st.session_state.user = username
                    st.session_state.login_time = datetime.now()
                    st.session_state.last_activity = datetime.now()
                    st.session_state.login_form_counter += 1
                    st.success("✅ Đăng nhập thành công!")
                else:
                    st.error("❌ Tài khoản hoặc mật khẩu không đúng!")

# ============================================
# SYNC FUNCTIONS (from app.py)
# ============================================

def run_full_dat_lookup(only_missing=False):
    """Tra cứu DAT cho toàn bộ học viên trong bảng DAT sử dụng đa luồng (ThreadPoolExecutor)"""
    if not st.session_state.dat_table:
        return 0, 0
        
    total_students = len(st.session_state.dat_table)
    progress_bar = st.progress(0)
    status_text = st.empty()
    log_container = st.expander("🕒 Nhật ký tra cứu thời gian thực", expanded=True)
    
    updated_count = 0
    skipped_count = 0
    failed_details = []
    log_messages = []
    
    # Chuẩn bị scraper trước (đăng nhập và lấy session) ở luồng chính
    if 'dat_scraper' not in st.session_state:
        st.session_state.dat_scraper = DatScraper()
    scraper = st.session_state.dat_scraper
    
    if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False):
        success, msg = scraper.login()
        if success:
            st.session_state.dat_logged_in = True
        else:
            st.warning(f"Lỗi đăng nhập DAT trước khi tra cứu: {msg}")
            return 0, 0
            
    # Lấy luôn danh sách khóa học ở thread chính để cache
    if not scraper.courses:
         scraper.get_courses()
    
    # Chọn ra các học viên cần tra cứu
    tasks = []
    for i, row in enumerate(st.session_state.dat_table):
        if not isinstance(row, dict): continue
        
        cccd = str(row.get('CCCD', '')).strip()
        name = str(row.get('Họ và tên', '')).strip()
        
        if only_missing:
            km = str(row.get('Tổng km', '')).strip()
            gio = str(row.get('Tổng giờ', '')).strip()
            if (km and km != '0' and km != '0.0') or (gio and gio != '0' and gio != '0.0'):
                skipped_count += 1
                continue
                
        if cccd or name:
            tasks.append({
                'index': i,
                'row': row,
                'cccd': cccd,
                'name': name,
                'birth_date': str(row.get('Ngày sinh', '')).strip(),
                'khoa_short': str(row.get('Khóa', '')).strip()
            })
            
    # Xử lý theo đa luồng
    processed_count = skipped_count
    
    def fetch_task(task_data):
        """Hàm thực thi cho mỗi thread."""
        display_name = task_data['name'] if task_data['name'] else task_data['cccd']
        fetched_data, err = fetch_dat_for_student_bg(
            task_data['cccd'], 
            task_data['name'], 
            task_data['khoa_short'], 
            task_data['birth_date'],
            scraper=scraper
        )
        return task_data, display_name, fetched_data, err

    progress_bar.progress(processed_count / total_students if total_students > 0 else 0)
    
    if tasks:
        MAX_WORKERS = 5
        with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
            future_to_task = {executor.submit(fetch_task, t): t for t in tasks}
            
            for future in concurrent.futures.as_completed(future_to_task):
                task_data, display_name, fetched_data, err = future.result()
                processed_count += 1
                row = task_data['row']
                
                status_text.text(f"Đang kiểm DAT: {display_name} ({processed_count}/{total_students})")
                
                if fetched_data:
                    row['Họ và tên'] = fetched_data.get('Họ và tên', task_data['name'])
                    row['CCCD'] = fetched_data.get('CCCD', task_data['cccd'])
                    row['Ngày sinh'] = fetched_data.get('Ngày sinh', task_data['birth_date'])
                    row['Mã học viên'] = fetched_data.get('Mã học viên', '')
                    row['Tổng km'] = fetched_data.get('Tổng km', '0')
                    row['Tổng giờ'] = fetched_data.get('Tổng giờ', '0')
                    row['Đêm'] = fetched_data.get('Đêm', '0')
                    if fetched_data.get('Mã khoá'):
                        row['Mã khoá'] = fetched_data['Mã khoá']
                    if fetched_data.get('Khóa') and fetched_data.get('Khóa') != '.':
                        row['Khóa'] = fetched_data['Khóa']
                    
                    khoa = str(row.get('Khóa', '')).strip()
                    row['Trạng thái'] = check_trang_thai_dat(
                        khoa, row['Tổng km'], row['Tổng giờ'], row['Đêm']
                    )
                    updated_count += 1
                    log_messages.append(f"✅ {display_name}: Thành công")
                else:
                    failed_details.append({'name': display_name, 'cccd': task_data['cccd'], 'error': err})
                    log_messages.append(f"❌ {display_name}: {err}")
                    
                log_container.text("\n".join(log_messages[-10:]))
                progress_bar.progress(processed_count / total_students)
                
    status_text.empty()
    progress_bar.empty()
    
    if updated_count > 0:
        save_dat_table()
        if 'dat_table_editor' in st.session_state:
            del st.session_state['dat_table_editor']
            
    if failed_details:
        with st.expander(f"⚠️ Chi tiết {len(failed_details)} học viên không cập nhật được", expanded=only_missing == False):
            st.write("Nguyên nhân thất bại:")
            for item in failed_details[:50]:
                st.write(f"- **{item['name']}** ({item['cccd']}): {item['error']}")
            if len(failed_details) > 50:
                st.write(f"... và {len(failed_details) - 50} học viên khác.")
            st.info("💡 Mẹo: Nếu báo 'Không tìm thấy', hãy kiểm tra CCCD hoặc Tên có đúng với trên website không.")
            
    return updated_count, skipped_count


def safe_print(*args, **kwargs):
    """Safe print that handles closed stdout"""
    try:
        print(*args, **kwargs)
    except (ValueError, IOError):
        # stdout is closed, skip printing
        pass


def sync_sheet1_to_sheet2():
    """
    Đồng bộ dữ liệu từ Sheet 1 sang Sheet 2 (DAT).
    Logic:
    - Sheet1 là nguồn chính (source of truth)
    - Sync theo khóa: CCCD (ưu tiên) hoặc Mã học viên
    - Giữ nguyên các cột DAT đã scrape (Tổng km, Tổng giờ, Đêm, Trạng thái)
    - Chỉ update khi Sheet1 có giá trị mới
    - Không xóa dữ liệu cũ trong Sheet2 nếu không trùng khóa
    """
    
    safe_print("=" * 60)
    safe_print("SYNC START: Sheet1 -> Sheet2")
    safe_print("=" * 60)
    
    # Debug: In ra dữ liệu đầu vào
    safe_print(f"DEBUG: student_table type = {type(st.session_state.student_table)}")
    safe_print(f"DEBUG: dat_table type = {type(st.session_state.dat_table)}")
    
    # Kiểm tra có dữ liệu trong Sheet 1 không
    if not st.session_state.student_table or len(st.session_state.student_table) == 0:
        safe_print("SYNC SKIP: Không có dữ liệu trong Sheet 1")
        st.warning("⚠️ Chưa có dữ liệu trong Sheet 1 (Thông tin học viên). Vui lòng thêm học viên trước khi đồng bộ!")
        return
    
    # Debug: In ra sample data từ Sheet1
    s1_sample = st.session_state.student_table[0] if st.session_state.student_table else {}
    safe_print(f"DEBUG: Sheet1 sample record = {s1_sample}")
    safe_print(f"DEBUG: Sheet1 columns = {list(s1_sample.keys()) if isinstance(s1_sample, dict) else 'N/A'}")
    
    st.info(f"📊 Đang đồng bộ {len(st.session_state.student_table)} học viên từ Sheet 1 sang Sheet 2...")
    
    # Khởi tạo dat_deleted_keys nếu chưa có
    if 'dat_deleted_keys' not in st.session_state:
        st.session_state.dat_deleted_keys = set()
    
    # Tạo lookup từ Sheet 2 (DAT) hiện tại - dùng CCCD làm khóa chính
    dat_cccd_map = {}  # Map CCCD -> row
    dat_mahv_map = {}  # Map Mã học viên -> row (backup key)
    
    safe_print(f"DEBUG: Building DAT lookup from {len(st.session_state.dat_table)} records...")
    
    for idx, row in enumerate(st.session_state.dat_table):
        if not isinstance(row, dict):
            safe_print(f"DEBUG: Row {idx} is not dict, skipping. Type={type(row)}")
            continue
        
        # Debug first few rows
        if idx < 3:
            safe_print(f"DEBUG: DAT row {idx} = {row}")
            safe_print(f"DEBUG: DAT row {idx} CCCD raw = '{row.get('CCCD', '')}'")
        
        cccd = normalize_cccd(row.get('CCCD', ''))
        mahv = str(row.get('Mã học viên', '')).strip()
        
        if idx < 3:
            safe_print(f"DEBUG: DAT row {idx} CCCD normalized = '{cccd}'")
        
        if cccd:
            dat_cccd_map[cccd] = {'index': idx, 'row': row}
        elif mahv:  # Chỉ dùng Mã HV nếu không có CCCD
            dat_mahv_map[mahv] = {'index': idx, 'row': row}
    
    safe_print(f"DEBUG: Sheet1 has {len(st.session_state.student_table)} students")
    safe_print(f"DEBUG: Sheet2 (DAT) has {len(st.session_state.dat_table)} records")
    safe_print(f"DEBUG: DAT lookup by CCCD: {len(dat_cccd_map)} records")
    safe_print(f"DEBUG: DAT lookup by Mã HV: {len(dat_mahv_map)} records")
    safe_print(f"DEBUG: DAT CCCD keys = {list(dat_cccd_map.keys())[:5]}...")  # First 5 keys
    
    new_count = 0
    update_count = 0
    skip_count = 0
    
    # Xử lý từng học viên trong Sheet 1
    for s1_idx, s1_row in enumerate(st.session_state.student_table):
        if not isinstance(s1_row, dict):
            safe_print(f"DEBUG: Sheet1 row {s1_idx} is not dict, type={type(s1_row)}")
            continue
        
        # Debug first few rows from Sheet1
        if s1_idx < 3:
            safe_print(f"DEBUG: Sheet1 row {s1_idx} = {s1_row}")
            safe_print(f"DEBUG: Sheet1 row {s1_idx} CCCD raw = '{s1_row.get('CCCD', '')}'")
            
        # Lấy thông tin từ Sheet 1
        cccd_raw = s1_row.get('CCCD', '')
        cccd = normalize_cccd(cccd_raw)
        name = normalize_name(s1_row.get('Họ và tên', ''))
        khoa = str(s1_row.get('Khoá', '')).strip()
        ngaysinh = s1_row.get('Ngày sinh', '')
        
        if s1_idx < 3:
            safe_print(f"DEBUG: Sheet1 row {s1_idx} CCCD normalized = '{cccd}'")
        
        # Bỏ qua nếu không có đủ thông tin để định danh
        if not cccd and not name:
            skip_count += 1
            safe_print(f"DEBUG: Row {s1_idx} skipped - no CCCD and no name")
            continue
        
        # Tìm trong Sheet 2 theo CCCD (ưu tiên)
        existing = None
        match_key = None
        
        if cccd:
            if cccd in dat_cccd_map:
                existing = dat_cccd_map[cccd]
                match_key = cccd
                safe_print(f"DEBUG: Found existing by CCCD '{cccd}' for row {s1_idx}")
            else:
                safe_print(f"DEBUG: CCCD '{cccd}' NOT found in dat_cccd_map for row {s1_idx}")
        
        if existing:
            # UPDATE: Học viên đã có trong DAT -> cập nhật thông tin cơ bản
            dat_row = existing['row']
            
            # Chỉ cập nhật nếu Sheet1 có giá trị mới
            updated = False
            
            if name and name != normalize_name(dat_row.get('Họ và tên', '')):
                old_name = dat_row.get('Họ và tên', '')
                dat_row['Họ và tên'] = s1_row.get('Họ và tên', '')
                updated = True
                safe_print(f"UPDATE: {match_key} - Tên: '{old_name}' -> '{name}'")
            
            if khoa and khoa != str(dat_row.get('Khóa', '')).strip():
                old_khoa = dat_row.get('Khóa', '')
                dat_row['Khóa'] = khoa
                updated = True
                safe_print(f"UPDATE: {match_key} - Khóa: '{old_khoa}' -> '{khoa}'")
            
            if ngaysinh and ngaysinh != str(dat_row.get('Ngày sinh', '')).strip():
                dat_row['Ngày sinh'] = ngaysinh
                updated = True
                safe_print(f"UPDATE: {match_key} - Ngày sinh updated")
            
            # Không cập nhật các cột DAT đã scrape (Tổng km, Tổng giờ, Đêm, Trạng thái)
            # Giữ nguyên giá trị cũ
            
            if updated:
                update_count += 1
                safe_print(f"UPDATE DONE: {match_key} updated successfully")
        else:
            # NEW: Học viên chưa có trong DAT -> thêm mới
            # Kiểm tra key xóa thủ công
            key = f"{name}_{khoa}"
            if key in st.session_state.dat_deleted_keys:
                safe_print(f"SKIP: {key} - Đã bị xóa thủ công trước đó")
                continue
            
            # Tạo row mới với dữ liệu từ Sheet1
            new_row = {
                'STT': len(st.session_state.dat_table) + 1,
                'Họ và tên': s1_row.get('Họ và tên', ''),
                'Mã học viên': '',  # Sẽ cập nhật khi scrape DAT
                'CCCD': cccd_raw if cccd_raw else '',  # Giữ nguyên CCCD gốc
                'Ngày sinh': ngaysinh,
                'Mã khoá': '',  # Sẽ cập nhật khi scrape DAT
                'Khóa': khoa,
                'Tổng km': '',  # Giữ trống, sẽ scrape sau
                'Tổng giờ': '',
                'Đêm': '',
                'Trạng thái': 'Không đạt'  # Default status
            }
            
            st.session_state.dat_table.append(new_row)
            new_count += 1
            safe_print(f"NEW: Row {s1_idx} - Thêm học viên mới '{name}' (CCCD: {cccd})")
    
    # Sắp xếp lại STT cho tất cả rows
    for i, row in enumerate(st.session_state.dat_table):
        if isinstance(row, dict):
            row['STT'] = i + 1
    
    # Lưu dữ liệu
    if new_count > 0 or update_count > 0:
        save_dat_table()
        safe_print(f"SYNC SAVE: Đã lưu {len(st.session_state.dat_table)} records vào DAT table")
    
    # In kết quả
    safe_print("=" * 60)
    safe_print(f"SYNC RESULT:")
    safe_print(f"  - NEW: {new_count} học viên mới")
    safe_print(f"  - UPDATE: {update_count} học viên cập nhật")
    safe_print(f"  - SKIP: {skip_count} bị bỏ qua")
    safe_print(f"  - TOTAL DAT: {len(st.session_state.dat_table)} records")
    safe_print("=" * 60)
    
    # Thông báo kết quả
    if new_count > 0 or update_count > 0:
        st.success(f"✅ Đồng bộ hoàn tất! Thêm {new_count} mới, cập nhật {update_count}.")
        
        # Auto chạy DAT lookup cho học viên mới nếu có
        if new_count > 0:
            st.info("🔄 Bắt đầu kiểm tra DAT tự động cho học viên mới...")
            updated_dat, skipped_dat = run_full_dat_lookup(only_missing=True)
            if updated_dat > 0:
                st.success(f"✅ Đã cập nhật DAT cho {updated_dat} học viên từ website.")
        
        st.rerun()
    else:
        st.info("ℹ️ Không có thay đổi nào. Tất cả học viên đã đồng bộ.")


def sync_sheet1_to_sheet2_silent():
    """
    Phiên bản silent của sync - không hiển thị UI, chỉ log ra console.
    Dùng cho auto sync.
    """
    safe_print("=" * 60)
    safe_print("SYNC SILENT START: Sheet1 -> Sheet2")
    safe_print("=" * 60)
    
    if not st.session_state.student_table or len(st.session_state.student_table) == 0:
        safe_print("SYNC SILENT SKIP: Không có dữ liệu Sheet 1")
        return
    
    if 'dat_deleted_keys' not in st.session_state:
        st.session_state.dat_deleted_keys = set()
    
    # Tạo lookup từ Sheet 2
    dat_cccd_map = {}
    for idx, row in enumerate(st.session_state.dat_table):
        if isinstance(row, dict):
            cccd = normalize_cccd(row.get('CCCD', ''))
            if cccd:
                dat_cccd_map[cccd] = {'index': idx, 'row': row}
    
    new_count = 0
    update_count = 0
    
    for s1_row in st.session_state.student_table:
        if not isinstance(s1_row, dict):
            continue
            
        cccd = normalize_cccd(s1_row.get('CCCD', ''))
        name = normalize_name(s1_row.get('Họ và tên', ''))
        khoa = str(s1_row.get('Khoá', '')).strip()
        ngaysinh = s1_row.get('Ngày sinh', '')
        
        if not cccd and not name:
            continue
        
        if cccd and cccd in dat_cccd_map:
            # Update existing
            dat_row = dat_cccd_map[cccd]['row']
            updated = False
            
            if name and name != normalize_name(dat_row.get('Họ và tên', '')):
                dat_row['Họ và tên'] = s1_row.get('Họ và tên', '')
                updated = True
            if khoa and khoa != str(dat_row.get('Khóa', '')).strip():
                dat_row['Khóa'] = khoa
                updated = True
            if ngaysinh and ngaysinh != str(dat_row.get('Ngày sinh', '')).strip():
                dat_row['Ngày sinh'] = ngaysinh
                updated = True
            
            if updated:
                update_count += 1
                safe_print(f"SILENT UPDATE: {cccd} - {name}")
        else:
            # Add new
            key = f"{name}_{khoa}"
            if key in st.session_state.dat_deleted_keys:
                continue
                
            new_row = {
                'STT': len(st.session_state.dat_table) + 1,
                'Họ và tên': s1_row.get('Họ và tên', ''),
                'Mã học viên': '',
                'CCCD': cccd,
                'Ngày sinh': ngaysinh,
                'Mã khoá': '',
                'Khóa': khoa,
                'Tổng km': '',
                'Tổng giờ': '',
                'Đêm': '',
                'Trạng thái': 'Không đạt'
            }
            st.session_state.dat_table.append(new_row)
            new_count += 1
            safe_print(f"SILENT NEW: {name} ({cccd})")
    
    # Resequence STT
    for i, row in enumerate(st.session_state.dat_table):
        if isinstance(row, dict):
            row['STT'] = i + 1
    
    if new_count > 0 or update_count > 0:
        save_dat_table()
    
    safe_print("=" * 60)
    safe_print(f"SYNC SILENT RESULT: NEW={new_count}, UPDATE={update_count}")
    safe_print("=" * 60)


def sync_sheet1_to_sheet2_force():
    """
    Force sync - đồng bộ tất cả học viên từ Sheet1 sang Sheet2 mà không kiểm tra existing.
    Dùng để debug khi sync thường không hoạt động.
    """
    import pandas as pd
    
    safe_print("=" * 60)
    safe_print("FORCE SYNC START")
    safe_print("=" * 60)
    
    if not st.session_state.student_table or len(st.session_state.student_table) == 0:
        st.error("❌ Không có dữ liệu trong Sheet 1")
        return
    
    st.warning("⚡ Force Sync: Đang xóa DAT cũ và tạo lại từ Sheet 1...")
    
    # Lưu lại các cột DAT quan trọng (nếu có)
    old_dat_data = {}
    for row in st.session_state.dat_table:
        if isinstance(row, dict):
            cccd = normalize_cccd(row.get('CCCD', ''))
            if cccd:
                old_dat_data[cccd] = {
                    'Tổng km': row.get('Tổng km', ''),
                    'Tổng giờ': row.get('Tổng giờ', ''),
                    'Đêm': row.get('Đêm', ''),
                    'Trạng thái': row.get('Trạng thái', 'Không đạt'),
                    'Mã học viên': row.get('Mã học viên', ''),
                    'Mã khoá': row.get('Mã khoá', '')
                }
    
    # Tạo DAT table mới từ Sheet1
    new_dat_table = []
    
    for idx, s1_row in enumerate(st.session_state.student_table):
        if not isinstance(s1_row, dict):
            continue
        
        cccd_raw = s1_row.get('CCCD', '')
        cccd = normalize_cccd(cccd_raw)
        name = s1_row.get('Họ và tên', '')
        khoa = str(s1_row.get('Khoá', '')).strip()
        ngaysinh = s1_row.get('Ngày sinh', '')
        
        # Tạo row mới
        new_row = {
            'STT': idx + 1,
            'Họ và tên': name,
            'Mã học viên': '',
            'CCCD': cccd_raw if cccd_raw else '',
            'Ngày sinh': ngaysinh,
            'Mã khoá': khoa,  # Dùng Khóa từ Sheet1 làm Mã khoá
            'Khóa': khoa,
            'Tổng km': '',
            'Tổng giờ': '',
            'Đêm': '',
            'Trạng thái': 'Không đạt'
        }
        
        # Giữ lại dữ liệu DAT cũ nếu có
        if cccd and cccd in old_dat_data:
            old_data = old_dat_data[cccd]
            new_row['Tổng km'] = old_data.get('Tổng km', '')
            new_row['Tổng giờ'] = old_data.get('Tổng giờ', '')
            new_row['Đêm'] = old_data.get('Đêm', '')
            new_row['Trạng thái'] = old_data.get('Trạng thái', 'Không đạt')
            new_row['Mã học viên'] = old_data.get('Mã học viên', '')
            safe_print(f"Giữ lại DAT data cho CCCD {cccd}")
        
        new_dat_table.append(new_row)
        safe_print(f"FORCE SYNC: Thêm row {idx + 1} - {name} ({cccd})")
    
    # Cập nhật session state
    st.session_state.dat_table = new_dat_table
    save_dat_table()
    
    safe_print(f"FORCE SYNC: Đã tạo {len(new_dat_table)} records")
    safe_print("=" * 60)
    
    st.success(f"✅ Force sync hoàn tất! Đã tạo {len(new_dat_table)} dòng trong DAT.")
    st.rerun()


# ============================================
# RUN ADMIN APP - Full UI
# ============================================

def run_admin_app():
    """Admin app - Full functionality with sync buttons"""
    
    # Load data from backup on startup
    if len(st.session_state.student_table) == 0:
        saved = load_student_table()
        if saved:
            st.session_state.student_table = saved
    if len(st.session_state.dat_table) == 0:
        saved_dat = load_dat_table()
        if saved_dat:
            st.session_state.dat_table = saved_dat
    
    # AUTO SYNC: Chạy ngầm khi có thay đổi dữ liệu
    # Không hiển thị UI, chỉ chạy logic đồng bộ tự động
    
    # FULL ADMIN UI FROM APP.PY
    setup_page_config()
    apply_custom_styles()
    init_config_session()
    show_header()
    
    # SIDEBAR
    with st.sidebar:
        st.markdown("""
        <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); padding: 0.5rem 0.75rem; border-radius: 8px; margin-bottom: 0.75rem; box-shadow: 0 2px 4px rgba(0,0,0,0.4), inset 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">
            <h3 style="color: white; margin: 0; font-size: 1rem; font-weight: 700; text-shadow: 1px 1px 2px rgba(0,0,0,0.3);">📁 Quản lý File</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # File uploader
        uploaded_files = st.file_uploader(
            "➕ Thêm file dữ liệu (.xls, .xlsx)",
            type=["xls", "xlsx"],
            accept_multiple_files=True,
            key="uploader_main"
        )
        
        if uploaded_files:
            for uploaded_file in uploaded_files:
                if uploaded_file.name not in st.session_state.dataframes:
                    with st.spinner(f"Đang đọc file {uploaded_file.name}..."):
                        try:
                            file_bytes = uploaded_file.read()
                            save_path = save_file_to_disk(file_bytes, uploaded_file.name)
                            if save_path:
                                sheets = load_excel_file(save_path)
                                if sheets:
                                    st.session_state.dataframes[uploaded_file.name] = sheets
                                    st.session_state.combined_df = combine_dataframes(
                                        st.session_state.dataframes, 
                                        existing_df=st.session_state.combined_df
                                    )
                                    if st.session_state.combined_df is not None:
                                        save_combined_df(st.session_state.combined_df)
                                    check_and_auto_sync()
                                    st.success(f"✅ Đã tải và đồng bộ: {uploaded_file.name}")
                                    st.rerun()
                        except Exception as e:
                            st.error(f"Lỗi khi tải file {uploaded_file.name}: {e}")

        # Show uploaded files
        if st.session_state.dataframes:
            with st.expander("📋 Danh sách file đã tải", expanded=True):
                for fn in list(st.session_state.dataframes.keys()):
                    col_f1, col_f2 = st.columns([4, 1])
                    with col_f1:
                        st.caption(f"📎 {fn}")
                    with col_f2:
                        if st.button("🗑️", key=f"del_{fn}", help=f"Xóa file {fn}"):
                            if delete_saved_file(fn):
                                del st.session_state.dataframes[fn]
                                if st.session_state.dataframes:
                                    st.session_state.combined_df = combine_dataframes(st.session_state.dataframes, existing_df=None)
                                    if st.session_state.combined_df is not None:
                                        save_combined_df(st.session_state.combined_df)
                                else:
                                    st.session_state.combined_df = None
                                check_and_auto_sync()
                                st.rerun()
        
        st.markdown("---")
        
        # Đồng bộ ngầm - hiển thị trạng thái
        with st.expander("📊 Trạng thái đồng bộ", expanded=True):
            s1_count = len(st.session_state.student_table)
            s2_count = len(st.session_state.dat_table)
            st.caption(f"👥 Sheet 1: {s1_count} học viên")
            st.caption(f"📋 Sheet 2: {s2_count} học viên")
            
            if s1_count > 0 and s2_count == 0:
                st.warning("⚠️ Chưa đồng bộ - Sheet 2 đang trống")
            elif s1_count != s2_count:
                st.info(f"ℹ️ Đang đồng bộ... ({s2_count}/{s1_count})")
            else:
                st.success(f"✅ Đã đồng bộ ({s2_count} học viên)")
            
            # Đồng bộ thủ công nếu cần debug
            if st.button("🔄 Đồng bộ ngay", use_container_width=True):
                with st.spinner("Đang đồng bộ..."):
                    sync_sheet1_to_sheet2()
                    st.rerun()
        
        st.markdown("---")
    
    # MAIN CONTENT TABS
    tab0, tab1, tab2 = st.tabs(["Bảng Thông tin", "Tổng hợp", "Báo cáo"])
    
    with tab0:
        sheet1_tab, sheet2_tab = st.tabs(["Thông tin Học viên (Sheet 1)", "DAT (Sheet 2)"])
        
        with sheet1_tab:
            st.markdown("""
            <div style="background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%); padding: 0.75rem 1rem; border-radius: 8px; margin-bottom: 1rem;">
                <h2 style="color: white; margin: 0; font-size: 1.5rem; font-weight: 700;">👥 Thông tin Học viên</h2>
            </div>
            """, unsafe_allow_html=True)
            
            # Auto load from backup
            if len(st.session_state.student_table) == 0:
                saved_table = load_student_table()
                if saved_table and len(saved_table) > 0:
                    st.session_state.student_table = saved_table
                else:
                    st.session_state.student_table = [{
                        'STT': 1, 'Họ và tên': '', 'Khoá': '', 'Ngày sinh': '',
                        'CCCD': '', 'Địa chỉ': '', 'Thầy': ''
                    }]
            
            # Form thêm học viên
            st.markdown("### Nhập thông tin")
            with st.form("form_tim_them", clear_on_submit=True):
                col_form1, col_form2, col_form3 = st.columns([1, 1, 1], gap="small")
                with col_form1:
                    new_name = st.text_input("Họ và tên:", key="new_name_form", placeholder="Ví dụ: Nguyễn Văn A")
                with col_form2:
                    new_file = st.text_input("Khóa:", key="new_file_form", placeholder="Ví dụ: Bk16")
                with col_form3:
                    new_thay = st.text_input("Thầy:", key="new_thay_form", placeholder="Ví dụ: Thầy Nguyễn Văn B")
                submitted = st.form_submit_button("Tìm và Thêm", type="primary")
            
            # Buttons
            col_btn2, col_btn3, col_btn4 = st.columns(3)
            with col_btn2:
                if st.button("Thêm Dòng Trống"):
                    new_stt = len(st.session_state.student_table) + 1
                    st.session_state.student_table.append({
                        'STT': new_stt, 'Họ và tên': '', 'Khoá': '',
                        'Ngày sinh': '', 'CCCD': '', 'Địa chỉ': '', 'Thầy': ''
                    })
                    save_student_table()
                    st.rerun()
            
            with col_btn3:
                if st.button("Xóa Tất cả"):
                    st.session_state.student_table = []
                    save_student_table()
                    st.rerun()
            
            with col_btn4:
                if st.button("🔄 Khôi phục dữ liệu"):
                    with st.spinner("Đang khôi phục..."):
                        saved_table = load_student_table()
                        if saved_table:
                            st.session_state.student_table = saved_table
                            st.success(f"✅ Đã khôi phục {len(saved_table)} dòng!")
                            st.rerun()
                        else:
                            st.warning("⚠️ Không tìm thấy backup!")
            
            # Student table display
            if st.session_state.student_table:
                st.markdown("### Thông tin Học viên")
                for i, row in enumerate(st.session_state.student_table):
                    row['STT'] = i + 1
                df_display = pd.DataFrame(st.session_state.student_table)
                edited_df = st.data_editor(df_display, use_container_width=True, num_rows="dynamic", key="student_editor")
                
                # Check if data changed and auto sync is enabled
                current_count = len(st.session_state.student_table)
                prev_count = st.session_state.get('prev_student_table_count', current_count)
                
                # Check if data was modified in the editor
                data_changed = False
                if edited_df is not None and not edited_df.equals(df_display):
                    # Update session state with edited data
                    st.session_state.student_table = edited_df.to_dict('records')
                    save_student_table()
                    data_changed = True
                    st.session_state.prev_student_table_count = len(st.session_state.student_table)
                
                # Auto sync if enabled and data changed - CHẠY NGẦM KHÔNG HIỂN THỊ
                if data_changed and st.session_state.sync_config.get('auto_sync_sheet1_to_sheet2', True):
                    # Chạy đồng bộ ngầm, không hiển thị thông báo
                    try:
                        sync_sheet1_to_sheet2_silent()
                    except Exception:
                        pass  # Bỏ qua lỗi, không hiển thị
        
        # --- AUTO SYNC ON LOAD - CHẠY NGẦM ---
        if st.session_state.sync_config.get('auto_sync_sheet1_to_sheet2', True):
            if len(st.session_state.student_table) > 0 and len(st.session_state.dat_table) == 0:
                # Chạy đồng bộ ngầm khi load trang
                sync_sheet1_to_sheet2_silent()
                st.rerun()
        
    with sheet2_tab:
            st.markdown("### 📊 Bảng DAT (Sheet 2)")
            
            # Auto load DAT from backup if empty - CHẠY NGẦM
            if len(st.session_state.dat_table) == 0:
                saved_dat = load_dat_table()
                if saved_dat and len(saved_dat) > 0:
                    st.session_state.dat_table = saved_dat
            
            if st.session_state.dat_table:
                df_dat = pd.DataFrame(st.session_state.dat_table)
                st.data_editor(df_dat, use_container_width=True, num_rows="dynamic", key="dat_editor")
    
    with tab1:
        st.markdown("### 📈 Tổng hợp dữ liệu")
        if st.session_state.combined_df is not None:
            st.dataframe(st.session_state.combined_df, use_container_width=True)
        else:
            st.info("Chưa có dữ liệu tổng hợp. Hãy upload file Excel.")
    
    with tab2:
        st.markdown("### 📋 Báo cáo")
        st.info("Tính năng báo cáo đang được phát triển.")
    
    show_footer()


# ============================================
# RUN USER APP
# ============================================

def run_user_app():
    """User app - Chạy giao diện tra cứu DAT"""
    # Khởi tạo DAT session state
    if 'dat_logged_in' not in st.session_state:
        st.session_state.dat_logged_in = False
    if 'dat_current_user' not in st.session_state:
        st.session_state.dat_current_user = None
    if 'dat_scraper' not in st.session_state:
        st.session_state.dat_scraper = None
    if 'dat_table' not in st.session_state:
        st.session_state.dat_table = []
    if 'dat_courses' not in st.session_state:
        st.session_state.dat_courses = {"ALL": "Tất cả các khóa"}
    if 'dat_search_results' not in st.session_state:
        st.session_state.dat_search_results = []
    if 'dat_selected_rows' not in st.session_state:
        st.session_state.dat_selected_rows = []
    if 'is_searching' not in st.session_state:
        st.session_state.is_searching = False
    if 'search_completed' not in st.session_state:
        st.session_state.search_completed = False
    
    st.session_state.dat_logged_in = True
    st.session_state.dat_current_user = st.session_state.get('user', 'user')
    
    if st.session_state.dat_scraper is None:
        st.session_state.dat_scraper = DatScraper()
    
    st.markdown("## 📋 Tra cứu DAT - Giao diện User")
    
    # Fetch courses
    if not st.session_state.dat_courses or st.session_state.dat_courses == {"ALL": "Tất cả các khóa"}:
        if st.session_state.dat_scraper:
            with st.spinner("Đang tải danh sách khóa học..."):
                try:
                    courses = st.session_state.dat_scraper.get_courses()
                    if courses:
                        st.session_state.dat_courses = courses
                except:
                    pass
    
    course_list = list(st.session_state.dat_courses.values()) if isinstance(st.session_state.dat_courses, dict) else []
    selected_course = st.selectbox("Chọn khóa học", options=["Tất cả"] + course_list, key="course_select")
    
    col1, col2, col3 = st.columns([2.5, 2.5, 1])
    with col1:
        keyword = st.text_input("Mã học viên / CCCD", key="search_keyword", placeholder="Nhập mã HV hoặc CCCD")
    with col2:
        fullname = st.text_input("Họ và tên", key="search_name", placeholder="Nhập họ tên")
    with col3:
        if st.button("🔎 Tra cứu", use_container_width=True):
            st.info("Đang tra cứu...")


# ============================================
# MAIN ENTRY POINT
# ============================================

def main():
    """Hàm chính - Entry point của ứng dụng"""
    init_session_state()
    
    st.set_page_config(
        page_title="Hệ thống Quản lý DAT",
        page_icon="🔐",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    if not st.session_state.authenticated:
        show_login_page()
    else:
        if st.session_state.role == "admin":
            with st.sidebar:
                st.markdown(f"""
                <div style="padding: 1rem; background: linear-gradient(135deg, #1e3a8a 0%, #1e40af 100%); 
                            border-radius: 8px; color: white;">
                    <h4>👤 {st.session_state.user}</h4>
                    <p>🔑 Role: {st.session_state.role}</p>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button("🔓 Đăng xuất", use_container_width=True):
                    logout()
                    st.rerun()
            
            run_admin_app()
        else:
            run_user_app()

if __name__ == "__main__":
    main()
