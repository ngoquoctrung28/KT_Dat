import os
import json
import pandas as pd
import streamlit as st
import db_utils
from datetime import datetime
import time
import io
import re

# Directory Constants - Using Centralized Persistent Storage
from config_utils import get_persistent_path, IS_RENDER

UPLOADED_FILES_DIR = get_persistent_path("uploaded_files")
BACKUP_DIR = get_persistent_path("backup_data")
DU_LIEU_DIR = "Dữ liệu"  # Source folder for Git-synchronized data (always relative to repo)

# Existing files redirected to persistent storage
STUDENT_TABLE_FILE = os.path.join(BACKUP_DIR, "student_table.json")
DAT_TABLE_FILE = os.path.join(BACKUP_DIR, "dat_table.json")
DAT_DELETED_KEYS_FILE = os.path.join(BACKUP_DIR, "dat_deleted_keys.json")
LT_TABLE_FILE = os.path.join(BACKUP_DIR, "report_lt_1.json")
CABIN_TABLE_FILE = os.path.join(BACKUP_DIR, "report_cabin_1.json")
DAT_TABLE_1_FILE = os.path.join(BACKUP_DIR, "report_dat_1.json")
DAT_TABLE_2_FILE = os.path.join(BACKUP_DIR, "dat_table_2.json")
LT_TABLE_2_FILE = os.path.join(BACKUP_DIR, "lt_table_2.json")
CABIN_TABLE_2_FILE = os.path.join(BACKUP_DIR, "cabin_table_2.json")
DAT_EXCEL_FILE = os.path.join(BACKUP_DIR, "last_uploaded_dat_file.xlsx")
DAT_EXCEL_INFO_FILE = os.path.join(BACKUP_DIR, "dat_excel_info.json")
COMBINED_DF_DIR = os.path.join(BACKUP_DIR, "combined_data")
EXPORTED_DATA_DIR = os.path.join(BACKUP_DIR, "exported_data")
DAT_DATA_DIR = os.path.join(BACKUP_DIR, "dat_data")
KHOA_SESSIONS_DIR = os.path.join(BACKUP_DIR, "khoa_sessions")
IMPORT_LOG_FILE = os.path.join(BACKUP_DIR, "import_history.json")

def ensure_dirs():
    """Ensures all necessary directories exist."""
    dirs = [UPLOADED_FILES_DIR, BACKUP_DIR, COMBINED_DF_DIR, EXPORTED_DATA_DIR, DAT_DATA_DIR, KHOA_SESSIONS_DIR]
    if os.path.exists(DU_LIEU_DIR):
        dirs.append(DU_LIEU_DIR)
        
    for d in dirs:
        try:
            if not os.path.exists(d):
                os.makedirs(d, exist_ok=True)
        except: pass

def sync_from_du_lieu_folder():
    """
    Tự động quét thư mục 'Dữ liệu' và nhập các file Excel vào hệ thống.
    Sử dụng cơ chế xử lý bộ nhớ đệm để tiết kiệm dung lượng.
    """
    if not os.path.exists(DU_LIEU_DIR):
        return False, "Thư mục 'Dữ liệu' không tồn tại"

    # Lấy danh sách lịch sử đã import
    # THÊM LOGIC ĐỂ FORCE RE-SYNC NẾU MUỐN (Xóa history cũ một lần)
    import_history = []
    
    # Một flag nhỏ để reset history nếu version logic đã thay đổi
    SYNC_VERSION = "v2" 
    
    if os.path.exists(IMPORT_LOG_FILE):
        try:
            with open(IMPORT_LOG_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                # Nếu file format cũ hoặc version cũ thì reset để re-sync với logic mới
                if isinstance(data, list) and len(data) > 0 and not any(isinstance(x, dict) and x.get('v') == SYNC_VERSION for x in data):
                    import_history = [] # Reset to re-process with new filename-detection logic
                else:
                    import_history = data if isinstance(data, list) else []
        except: pass

    files = [f for f in os.listdir(DU_LIEU_DIR) if f.lower().endswith(('.xls', '.xlsx'))]
    if not files:
        return False, "Không tìm thấy file Excel trong thư mục 'Dữ liệu'"

    imported_count = 0
    for filename in files:
        file_path = os.path.join(DU_LIEU_DIR, filename)
        file_size = os.path.getsize(file_path)
        file_key = f"{filename}_{file_size}"
        
        if file_key in import_history:
            continue

        try:
            with open(file_path, 'rb') as f:
                file_bytes = f.read()
                success, msg = process_excel_bytes_to_state(file_bytes, filename)
                if success:
                    import_history.append(file_key)
                    imported_count += 1
        except Exception as e:
            print(f"Lỗi khi tự động import {filename}: {e}")

    # Lưu lại lịch sử kèm version
    ensure_dirs()
    try:
        # Gắn thêm tag version vào item đầu tiên hoặc quản lý dạng dict
        log_data = import_history
        if SYNC_VERSION not in str(log_data):
            log_data.insert(0, {"v": SYNC_VERSION})
            
        with open(IMPORT_LOG_FILE, 'w', encoding='utf-8') as f:
            json.dump(log_data, f, ensure_ascii=False, indent=2)
    except: pass
    
    # 5. Refresh dropdowns trong session state
    if imported_count > 0:
        refresh_dat_courses_from_db()
    
    return True, f"Đã đồng bộ thành công {imported_count} file mới."

def refresh_dat_courses_from_db():
    """Lấy danh sách Khóa duy nhất từ tables để hiển thị dropdown."""
    courses = {"ALL": "Tất cả các khóa"}
    
    # Từ student table
    for s in st.session_state.get('student_table', []):
        k = str(s.get('Khóa') or s.get('Khoá', '')).strip()
        if k and k != 'nan': courses[k] = k
        
    # Từ dat table
    for d in st.session_state.get('dat_table', []):
        k = str(d.get('Khóa') or d.get('Mã khoá', '')).strip()
        if k and k != 'nan': courses[k] = k
        
    st.session_state.dat_courses = courses

def get_column_width(data, column_name, min_width=10, max_width=50):
    """Calculates column width based on content."""
    if column_name not in data.columns:
        return min_width
    max_len = len(str(column_name))
    for value in data[column_name]:
        if pd.notna(value):
            max_len = max(max_len, len(str(value)))
    return max(min_width, min(max_len + 2, max_width))

def save_combined_excel():
    """Saves both Student and DAT tables to a single Excel file (data.xlsx)."""
    try:
        ensure_dirs()
        file_path = "data.xlsx"
        with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
            workbook = writer.book
            header_format = workbook.add_format({'bold': True, 'text_wrap': True, 'valign': 'top', 'fg_color': '#D7E4BC', 'border': 1, 'align': 'center'})
            data_format = workbook.add_format({'text_wrap': True, 'valign': 'top', 'border': 1})
            
            # Sheet 1: Student Info
            _write_sheet(writer, st.session_state.student_table, 'Thông tin Học viên', header_format, data_format, ['STT', 'Họ và tên', 'Khoá', 'Ngày sinh', 'CCCD', 'Địa chỉ', 'Thầy'])
            # Sheet 2: DAT
            _write_sheet(writer, st.session_state.dat_table, 'DAT', header_format, data_format, ['STT', 'Họ và tên', 'Mã học viên', 'CCCD', 'Ngày sinh', 'Mã khoá', 'Tổng km', 'Tổng giờ', 'Đêm', 'Trạng thái'])
            # Sheet 3: LT
            _write_sheet(writer, st.session_state.lt_table, 'LT', header_format, data_format, ['STT', 'Khóa', 'Tên', 'Ngày sinh', 'Trạng thái', 'Điểm'])
            # Sheet 4: CABIN
            _write_sheet(writer, st.session_state.cabin_table, 'CABIN', header_format, data_format, ['STT', 'Họ và tên', 'Ngày sinh', 'CCCD', 'KHÓA', 'GIỜ HỌC', 'SỐ BÀI HỌC', 'GHI CHÚ'])
        return True, file_path
    except Exception as e:
        return False, str(e)

def _write_sheet(writer, table_data, sheet_name, header_format, data_format, default_cols):
    """Helper to write a table to an Excel sheet."""
    df = pd.DataFrame(table_data) if table_data else pd.DataFrame(columns=default_cols)
    df.to_excel(writer, index=False, sheet_name=sheet_name)
    worksheet = writer.sheets[sheet_name]
    for col_num, col_name in enumerate(df.columns):
        worksheet.write(0, col_num, col_name, header_format)
        width = get_column_width(df, col_name)
        worksheet.set_column(col_num, col_num, width, data_format)
    # Set row heights
    for row_num in range(1, len(df) + 1):
        max_h = 15
        for col_num in range(len(df.columns)):
            val = str(df.iloc[row_num-1, col_num]) if pd.notna(df.iloc[row_num-1, col_num]) else ""
            if len(val) > 30:
                max_h = max(max_h, (len(val)//30 + 1) * 15)
        worksheet.set_row(row_num, max_h)

def save_student_table():
    """Saves student table to SQLite."""
    try:
        ensure_dirs()
        # Save to database row by row
        for row in st.session_state.student_table:
            db_utils.save_student_entry(
                cccd=row.get('CCCD', ''),
                full_name=row.get('Họ và tên', ''),
                dob=row.get('Ngày sinh', ''),
                address=row.get('Địa chỉ', ''),
                instructor=row.get('Thầy', '')
            )
        # Note: save_combined_excel is now manual to save time
        return True
    except Exception as e:
        print(f"Error saving student table: {e}")
        return False

def save_dat_table():
    """Saves DAT table to SQLite."""
    try:
        ensure_dirs()
        for row in st.session_state.dat_table:
            db_utils.save_dat_entry(
                cccd=row.get('CCCD', ''),
                name=row.get('Họ và tên', ''),
                student_code=row.get('Mã học viên', ''),
                course=row.get('Khóa', ''),
                course_code=row.get('Mã khoá', ''),
                km=float(row.get('Tổng km', 0) or 0),
                hours=float(row.get('Tổng giờ', 0) or 0),
                night=float(row.get('Đêm', 0) or 0),
                status=row.get('Trạng thái', 'Không đạt')
            )
        return True
    except Exception as e:
        print(f"Error saving DAT table: {e}")
        return False

def load_lt_table():
    if os.path.exists(LT_TABLE_FILE):
        with open(LT_TABLE_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []

def load_cabin_table():
    if os.path.exists(CABIN_TABLE_FILE):
        with open(CABIN_TABLE_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []

def save_lt_table():
    try:
        ensure_dirs()
        with open(LT_TABLE_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.report_lt_1, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def save_cabin_table():
    try:
        ensure_dirs()
        with open(CABIN_TABLE_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.report_cabin_1, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def save_dat_table_1():
    """Saves DAT(1) table."""
    try:
        ensure_dirs()
        with open(DAT_TABLE_1_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.report_dat_1, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def load_dat_table_1():
    if os.path.exists(DAT_TABLE_1_FILE):
        with open(DAT_TABLE_1_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []
def save_dat_table_2():
    """Saves DAT(2) table."""
    try:
        ensure_dirs()
        with open(DAT_TABLE_2_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.dat_table_2, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def save_lt_table_2():
    """Saves LT(2) table."""
    try:
        ensure_dirs()
        with open(LT_TABLE_2_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.lt_table_2, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def save_cabin_table_2():
    """Saves CABIN(2) table."""
    try:
        ensure_dirs()
        with open(CABIN_TABLE_2_FILE, 'w', encoding='utf-8') as f:
            json.dump(st.session_state.cabin_table_2, f, ensure_ascii=False, indent=2)
        return True
    except: return False

def load_dat_table_2():
    if os.path.exists(DAT_TABLE_2_FILE):
        with open(DAT_TABLE_2_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []

def load_lt_table_2():
    if os.path.exists(LT_TABLE_2_FILE):
        with open(LT_TABLE_2_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []

def load_cabin_table_2():
    if os.path.exists(CABIN_TABLE_2_FILE):
        with open(CABIN_TABLE_2_FILE, 'r', encoding='utf-8') as f:
            try: return json.load(f)
            except: pass
    return []

@st.cache_data(ttl=300)
def load_dat_table():
    """Loads DAT table from SQLite."""
    return db_utils.get_dat_table()

@st.cache_data(ttl=300)
def load_student_table():
    """Loads student table from SQLite."""
    return db_utils.get_student_table()

def migrate_json_to_sqlite():
    """Migrates existing JSON data to SQLite once."""
    try:
        # Check if we have records in SQLite already
        stats = db_utils.get_db_stats()
        if stats.get('students', 0) > 0:
            return False # Already migrated
            
        # Migrate Students
        if os.path.exists(STUDENT_TABLE_FILE):
            with open(STUDENT_TABLE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for row in data:
                    db_utils.save_student_entry(
                        cccd=row.get('CCCD', ''),
                        full_name=row.get('Họ và tên', ''),
                        dob=row.get('Ngày sinh', ''),
                        address=row.get('Địa chỉ', ''),
                        instructor=row.get('Thầy', '')
                    )
        
        # Migrate DAT
        if os.path.exists(DAT_TABLE_FILE):
            with open(DAT_TABLE_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                for row in data:
                    db_utils.save_dat_entry(
                        cccd=row.get('CCCD', ''),
                        name=row.get('Họ và tên', ''),
                        student_code=row.get('Mã học viên', ''),
                        course=row.get('Khóa', ''),
                        course_code=row.get('Mã khoá', ''),
                        km=float(row.get('Tổng km', 0) or 0),
                        hours=float(row.get('Tổng giờ', 0) or 0),
                        night=float(row.get('Đêm', 0) or 0),
                        status=row.get('Trạng thái', 'Không đạt')
                    )
        return True
    except Exception as e:
        print(f"Migration Error: {e}")
        return False

@st.cache_data(ttl=600)
def load_latest_combined_df():
    """Loads the latest combined dataframe from saved files."""
    if not os.path.exists(UPLOADED_FILES_DIR): return None
    files = [f for f in os.listdir(UPLOADED_FILES_DIR) if f.lower().endswith(('.xlsx', '.xls'))]
    if not files: return None
    
    dataframes = {}
    for fn in files:
        sheets = load_excel_file(os.path.join(UPLOADED_FILES_DIR, fn))
        if sheets: dataframes[fn] = sheets
    
    return combine_dataframes(dataframes)

def load_initial_data():
    """Performs a lightweight initial data loading. More data loaded on demand."""
    ensure_dirs()
    
    # Load primary tables from SQLite (Cached)
    st.session_state.student_table = load_student_table() or []
    st.session_state.dat_table = load_dat_table() or []
    
    # Other tables will be loaded on demand or lazily here if small
    st.session_state.report_dat_1 = load_dat_table_1() or []
    st.session_state.report_lt_1 = load_lt_table() or []
    st.session_state.report_cabin_1 = load_cabin_table() or []
    
    # Build combined_df for search/validation context
    rebuild_combined_df()
    
    if 'dataframes' not in st.session_state:
        st.session_state.dataframes = {}

def rebuild_combined_df():
    """Tái cấu trúc combined_df từ dữ liệu hiện tại trong session_state."""
    df_s = pd.DataFrame(st.session_state.student_table)
    df_d = pd.DataFrame(st.session_state.dat_table)
    
    if not df_s.empty and not df_d.empty:
        # Chuẩn hóa cột để combine
        df_s_copy = df_s.copy()
        df_d_copy = df_d.copy()
        if 'Nguồn_File' not in df_s_copy.columns: df_s_copy['Nguồn_File'] = 'Hệ thống'
        if 'Sheet' not in df_s_copy.columns: df_s_copy['Sheet'] = 'Thông tin Học viên'
        if 'Nguồn_File' not in df_d_copy.columns: df_d_copy['Nguồn_File'] = 'Hệ thống'
        if 'Sheet' not in df_d_copy.columns: df_d_copy['Sheet'] = 'DAT'
        
        st.session_state.combined_df = pd.concat([df_s_copy, df_d_copy], ignore_index=True)
    elif not df_s.empty:
        st.session_state.combined_df = df_s
    elif not df_d.empty:
        st.session_state.combined_df = df_d
    else:
        st.session_state.combined_df = None
            
    if 'dataframes' not in st.session_state:
        st.session_state.dataframes = {}

@st.cache_data(ttl=600, show_spinner=False)
def load_from_data_xlsx():
    """Loads both sheets from data.xlsx."""
    if not os.path.exists("data.xlsx"): return None, None
    try:
        excel = pd.ExcelFile("data.xlsx", engine='openpyxl')
        s_table, d_table = None, None
        from ai_utils import deduplicate_student_table, deduplicate_dat_table
        if 'Thông tin Học viên' in excel.sheet_names:
            df = pd.read_excel(excel, sheet_name='Thông tin Học viên', dtype=str)
            # Làm sạch .0 nếu có
            for col in df.columns:
                if any(kw in str(col).lower() for kw in ['cccd', 'cmnd', 'mã học viên', 'ma hoc vien', 'id']):
                    df[col] = df[col].apply(clean_numeric_string)
            s_table = deduplicate_student_table(df.to_dict('records'))
            for i, row in enumerate(s_table): row['STT'] = i + 1
        if 'DAT' in excel.sheet_names:
            df = pd.read_excel(excel, sheet_name='DAT', dtype=str)
            # Làm sạch .0 nếu có
            for col in df.columns:
                if any(kw in str(col).lower() for kw in ['cccd', 'cmnd', 'mã học viên', 'ma hoc vien', 'id']):
                    df[col] = df[col].apply(clean_numeric_string)
            d_table = deduplicate_dat_table(df.to_dict('records'))
            for i, row in enumerate(d_table): row['STT'] = i + 1
        return s_table, d_table
    except: return None, None
def cleanup_duplicates_in_data_xlsx():
    """Cleans up duplicates in data.xlsx and syncs session state."""
    if not os.path.exists("data.xlsx"):
        return False, "❌ Không tìm thấy file data.xlsx"
    
    try:
        excel_file = pd.ExcelFile("data.xlsx", engine='openpyxl')
        student_table_updated = False
        removed_student = 0
        from ai_utils import deduplicate_student_table, deduplicate_dat_table
        
        if 'Thông tin Học viên' in excel_file.sheet_names:
            df_student = pd.read_excel(excel_file, sheet_name='Thông tin Học viên', dtype=str)
            if not df_student.empty:
                student_list = df_student.to_dict('records')
                deduplicated_students = deduplicate_student_table(student_list)
                removed_student = len(student_list) - len(deduplicated_students)
                if removed_student > 0:
                    for i, student in enumerate(deduplicated_students):
                        student['STT'] = i + 1
                    st.session_state.student_table = deduplicated_students
                    student_table_updated = True
                else:
                    for i, student in enumerate(deduplicated_students):
                        student['STT'] = i + 1
                    st.session_state.student_table = deduplicated_students
        
        dat_table_updated = False
        removed_dat = 0
        if 'DAT' in excel_file.sheet_names:
            df_dat = pd.read_excel(excel_file, sheet_name='DAT', dtype=str)
            if not df_dat.empty:
                dat_list = df_dat.to_dict('records')
                deduplicated_dat = deduplicate_dat_table(dat_list)
                removed_dat = len(dat_list) - len(deduplicated_dat)
                if removed_dat > 0:
                    for i, dat_row in enumerate(deduplicated_dat):
                        dat_row['STT'] = i + 1
                    st.session_state.dat_table = deduplicated_dat
                    dat_table_updated = True
                else:
                    for i, dat_row in enumerate(deduplicated_dat):
                        dat_row['STT'] = i + 1
                    st.session_state.dat_table = deduplicated_dat
        
        if student_table_updated or dat_table_updated or (removed_student == 0 and removed_dat == 0):
            if 'Thông tin Học viên' in excel_file.sheet_names:
                with open(STUDENT_TABLE_FILE, 'w', encoding='utf-8') as f:
                    json.dump(st.session_state.student_table, f, ensure_ascii=False, indent=2)
            if 'DAT' in excel_file.sheet_names:
                with open(DAT_TABLE_FILE, 'w', encoding='utf-8') as f:
                    json.dump(st.session_state.dat_table, f, ensure_ascii=False, indent=2)
            save_combined_excel()
            
            if removed_student > 0 or removed_dat > 0:
                return True, f"✅ Đã xóa {removed_student} dòng trùng lặp và cập nhật data.xlsx!"
            return True, "✅ Không có dữ liệu trùng lặp. Dữ liệu đã được đồng bộ!"
        return True, "Không có thay đổi nào"
    except Exception as e:
        return False, f"Lỗi: {str(e)}"
def save_dat_excel_file(uploaded_file):
    try:
        ensure_dirs()
        fb = uploaded_file.read()
        with open(DAT_EXCEL_FILE, 'wb') as f: f.write(fb)
        info = {'filename': uploaded_file.name, 'size': len(fb), 'uploaded_at': datetime.now().isoformat()}
        with open(DAT_EXCEL_INFO_FILE, 'w', encoding='utf-8') as f:
            json.dump(info, f, ensure_ascii=False, indent=2)
        uploaded_file.seek(0)
        return True
    except: return False

def load_dat_excel_info():
    try:
        if os.path.exists(DAT_EXCEL_INFO_FILE):
            with open(DAT_EXCEL_INFO_FILE, 'r', encoding='utf-8') as f: return json.load(f)
    except: pass
    return None

def get_saved_dat_excel_path():
    return DAT_EXCEL_FILE if os.path.exists(DAT_EXCEL_FILE) else None

def delete_saved_file(filename):
    try:
        path = os.path.join(UPLOADED_FILES_DIR, filename)
        if os.path.exists(path): os.remove(path)
        return True
    except: return False

def save_file_to_disk(file_bytes, filename):
    try:
        ensure_dirs()
        path = os.path.join(UPLOADED_FILES_DIR, filename)
        with open(path, 'wb') as f: f.write(file_bytes)
        return path
    except: return None

def load_excel_file(file, filename=None):
    """Đọc file Excel với khả năng nhận diện header thông minh cho từng sheet."""
    try:
        # Sử dụng engine phù hợp
        if filename is None:
            filename = getattr(file, 'name', str(file)).lower()
        else:
            filename = filename.lower()
            
        engine = 'openpyxl' if filename.endswith('.xlsx') else 'xlrd'
        excel_file = pd.ExcelFile(file, engine=engine)
        
        sheets_data = {}
        for sn in excel_file.sheet_names:
            # 1. Đọc thô 30 dòng đầu để tìm header
            # Không ép kiểu astype(str) mà dùng dtype=str để bảo toàn số 0 ở đầu
            raw_df_head = pd.read_excel(excel_file, sheet_name=sn, header=None, nrows=30, engine=engine, dtype=str)
            
            header_row_idx = 0
            found_header = False
            
            for i, row in raw_df_head.iterrows():
                row_str = " ".join(str(val) for val in row.values).lower()
                # Keywords để nhận diện dòng tiêu đề (bao gồm cả TCVN3/ABC)
                if any(k in row_str for k in ['họ và tên', 'tên học viên', 'ho va ten', 'hoï vaø teän', 'stt', 'số tt', 'ngày sinh', 'cccd', 'địa chỉ', 'nơi cư trú', 'quê quán', 'trú quán', 'nôi cö truù']):
                    header_row_idx = i
                    found_header = True
                    break
            
            # 2. Đọc lại với header đúng và bảo toàn định dạng chuỗi
            if found_header:
                df = pd.read_excel(excel_file, sheet_name=sn, header=header_row_idx, engine=engine, dtype=str)
            else:
                df = pd.read_excel(excel_file, sheet_name=sn, engine=engine, dtype=str)
            
            if not df.empty:
                # 3. Làm sạch các cột ID/CCCD để tránh lỗi .0 và mất số 0 ở đầu
                for col in df.columns:
                    col_lower = str(col).lower()
                    if any(kw in col_lower for kw in ['cccd', 'cmnd', 'mã học viên', 'ma hoc vien', 'mã hv', 'id', 'mã số']):
                        df[col] = df[col].apply(clean_numeric_string)
                
                sheets_data[sn] = df
                
        return sheets_data
    except Exception as e:
        # Log lỗi nếu cần (trong console)
        print(f"Error loading {file}: {e}")
        return None

def clean_numeric_string(val):
    """Hàm bổ trợ để làm sạch dữ liệu số từ Excel."""
    if pd.isna(val): return ""
    # Nếu là float nguyên (có .0 ở cuối khi chuyển sang string)
    s = str(val).strip()
    if s.endswith('.0'):
        s = s[:-2]
    return s

def combine_dataframes(dataframes_dict, existing_df=None):
    """Kết hợp dữ liệu từ nhiều sheets/files thành một DataFrame duy nhất."""
    all_dfs = []
    
    # 1. Thêm dữ liệu cũ (nếu có)
    if existing_df is not None and not existing_df.empty:
        all_dfs.append(existing_df)
        
    # 2. Thêm dữ liệu mới từ dict
    for fn, sheets in dataframes_dict.items():
        if not isinstance(sheets, dict): continue
        for sn, df in sheets.items():
            # Kiểm tra xem sheet này đã có trong all_dfs chưa
            already_exists = False
            if existing_df is not None and not existing_df.empty:
                if 'Nguồn_File' in existing_df.columns and 'Sheet' in existing_df.columns:
                    if ((existing_df['Nguồn_File'] == fn) & (existing_df['Sheet'] == sn)).any():
                        already_exists = True
            
            if not already_exists:
                df = df.copy()
                df['Nguồn_File'] = fn
                df['Sheet'] = sn
                all_dfs.append(df)
            
    if not all_dfs: return None
    return pd.concat(all_dfs, ignore_index=True)

def process_excel_bytes_to_state(file_bytes, filename):
    """
    Xử lý file Excel từ bộ nhớ (không lưu file vật lý lên disk).
    Chiết xuất dữ liệu và đồng bộ trực tiếp vào session_state và SQLite.
    """
    try:
        # 1. Đọc file từ memory
        file_io = io.BytesIO(file_bytes)
        sheets_data = load_excel_file(file_io, filename=filename)
        
        # 1.5 Nhận diện khóa từ tên file (Ví dụ: "BC 1 B.01 K18.xls" -> "B.01 K18")
        filename_khoa = ""
        # Match pattern kiểu: B.01 K18, C1K16, BK16, B2K116, B2-K120
        # Cập nhật: Thêm dấu chấm '.' vào pattern để nhận diện tốt hơn (VD: B.01 K18)
        fn_match = re.search(r'([A-Z0-9.]+[\s-]*K\d+)', filename, re.I)
        if fn_match:
            filename_khoa = fn_match.group(1).upper().strip()

        # 2. Nhận diện và phân loại dữ liệu (Student vs DAT)
        import_count = 0
        
        # Mẫu xác định sheet học viên
        student_keywords = ['thông tin', 'học viên', 'hoc vien', 'danh sách', 'danh sach']
        # Mẫu xác định sheet DAT
        dat_keywords = ['dat', 'báo cáo dat', 'bao cao dat', 'km', 'giờ']

        for sn, df in sheets_data.items():
            sn_lower = sn.lower()
            df_cols_lower = [str(c).lower().strip() for c in df.columns]
            
            # === Mở rộng bộ lọc: không chỉ dựa vào tên sheet mà còn kiểm tra cột ===
            has_dat_cols  = any(c in df_cols_lower for c in ['mã học viên', 'maõ hv', 'tổng km', 'tổng giờ'])
            has_student_cols = any(c in df_cols_lower for c in ['cccd', 'cmnd', 'họ và tên', 'ho va ten'])
            is_student_sheet = (any(k in sn_lower for k in student_keywords) or has_student_cols) and not has_dat_cols
            is_dat_sheet = any(k in sn_lower for k in dat_keywords) or has_dat_cols
            # Xử lý sheet Thông tin học viên
            if is_student_sheet:
                from excel_processor import process_student_sheet
                students = process_student_sheet(df)
                if students:
                    # Merge vào session_state.student_table (Deduplicate by CCCD)
                    existing_cccds = {s.get('CCCD') for s in st.session_state.student_table if s.get('CCCD')}
                    for s in students:
                        # Chuẩn hóa Field Name
                        if 'Khoá' in s: s['Khóa'] = s.pop('Khoá')
                        
                        # Gán Khóa từ tên file nếu trống
                        if not s.get('Khóa') and filename_khoa:
                            s['Khóa'] = filename_khoa
                        
                        cccd = s.get('CCCD')
                        if cccd and cccd not in existing_cccds:
                            st.session_state.student_table.append(s)
                            import_count += 1
            
            # Xử lý sheet DAT
            if is_dat_sheet:
                from excel_processor import process_dat_sheet
                dat_records = process_dat_sheet(df)
                if dat_records:
                    # Merge vào session_state.dat_table
                    # Duyệt và gán Khóa nếu thiếu
                    for d in dat_records:
                        # Chuẩn hóa Field Name
                        if 'Mã khoá' in d: d['Khóa'] = d.pop('Mã khoá')
                        if 'Khoá' in d: d['Khóa'] = d.pop('Khoá')
                        
                        if not d.get('Khóa') and filename_khoa:
                            d['Khóa'] = filename_khoa
                            
                    existing_keys = {f"{d.get('CCCD')}_{d.get('Khóa')}" for d in st.session_state.dat_table if d.get('CCCD')}
                    for d in dat_records:
                        key = f"{d.get('CCCD')}_{d.get('Khóa')}"
                        if key not in existing_keys:
                            st.session_state.dat_table.append(d)
                            import_count += 1

        # 3. Lưu vào SQLite if added
        if import_count > 0:
            save_student_table()
            save_dat_table()
            
        # 4. LUÔN Cập nhật combined_df để hỗ trợ tìm kiếm (Kể cả khi count = 0)
        rebuild_combined_df()

        if import_count > 0:
            return True, f"✅ Đã đồng bộ thành công {import_count} bản ghi từ file '{filename}'."
        return True, f"✅ File '{filename}' đã được nhận diện (không có dữ liệu mới cần thêm)."
    except Exception as e:
        import traceback
        return False, f"❌ Lỗi xử lý file: {str(e)}\n\nChi tiết: {traceback.format_exc()}"


def save_combined_df(df):
    """Lưu dataframe tổng hợp vào disk (Chỉ lưu nếu thực sự cần thiết để tiết kiệm bộ nhớ)"""
    if df is None or df.empty: return False
    try:
        # Tối ưu: Chỉ lưu file cuối cùng, không lưu nhiều bản sao timestamp
        ensure_dirs()
        path = os.path.join(BACKUP_DIR, "data_combined_latest.xlsx")
        df.to_excel(path, index=False)
        return True
    except: return False

def check_and_auto_sync():
    """Checks if auto-sync is needed and runs it."""
    if st.session_state.sync_config.get('sync_enabled'):
        last_sync = st.session_state.sync_config.get('last_auto_sync_time', 0)
        interval = st.session_state.sync_config.get('auto_sync_interval', 600)
        if time.time() - last_sync > interval:
            try:
                save_student_table()
                st.session_state.sync_config['last_auto_sync_time'] = time.time()
                st.session_state.sync_config['last_sync'] = datetime.now().isoformat()
                return True
            except: pass
    return False

def save_exported_data(df, format_type='excel'):
    """Lưu dữ liệu đã xuất vào folder backup."""
    try:
        ensure_dirs()
        from datetime import datetime
        ts = datetime.now().strftime('%Y%m%d_%H%M%S')
        ext = 'xlsx' if format_type == 'excel' else 'csv'
        filename = f"exported_data_{ts}.{ext}"
        path = os.path.join(EXPORTED_DATA_DIR, filename)
        
        if format_type == 'excel':
            df.to_excel(path, index=False)
        else:
            df.to_csv(path, index=False, encoding='utf-8-sig')
        return True
    except:
        return False

# --- MULTI-SESSION BACKUP SYSTEM ---

def get_available_backups():
    """Returns a list of saved khoa sessions, sorted by date."""
    ensure_dirs()
    if not os.path.exists(KHOA_SESSIONS_DIR): return []
    
    sessions = []
    for d in os.listdir(KHOA_SESSIONS_DIR):
        path = os.path.join(KHOA_SESSIONS_DIR, d)
        if os.path.isdir(path):
            # Try to get metadata if possible
            st_info = os.stat(path)
            sessions.append({
                'name': d,
                'path': path,
                'created_at': datetime.fromtimestamp(st_info.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
            })
    
    # Sort by creation time descending
    sessions.sort(key=lambda x: x['created_at'], reverse=True)
    return sessions

def backup_all_tables(session_name):
    """Zaps a full snapshot of current data into a new session folder."""
    try:
        ensure_dirs()
        # Clean session name for folder
        safe_name = "".join([c for c in session_name if c.isalnum() or c in (' ', '_', '-')]).strip()
        if not safe_name: safe_name = f"Session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        session_path = os.path.join(KHOA_SESSIONS_DIR, safe_name)
        if not os.path.exists(session_path):
            os.makedirs(session_path)
        
        # Files to backup
        files_to_sync = {
            "student_table": st.session_state.get('student_table', []),
            "dat_table": st.session_state.get('dat_table', []),
            "report_dat_1": st.session_state.get('report_dat_1', []),
            "report_lt_1": st.session_state.get('report_lt_1', []),
            "report_cabin_1": st.session_state.get('report_cabin_1', []),
            "dat_table_2": st.session_state.get('dat_table_2', []),
            "lt_table_2": st.session_state.get('lt_table_2', []),
            "cabin_table_2": st.session_state.get('cabin_table_2', []),
        }
        
        for fname, data in files_to_sync.items():
            fpath = os.path.join(session_path, f"{fname}.json")
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        return True, f"✅ Đã sao lưu thành công khóa '{session_name}'!"
    except Exception as e:
        return False, f"❌ Lỗi sao lưu: {str(e)}"

def load_backup_session(session_name):
    """Restores all tables from a saved session."""
    try:
        session_path = os.path.join(KHOA_SESSIONS_DIR, session_name)
        if not os.path.exists(session_path):
            return False, "❌ Không tìm thấy khóa này!"
            
        mapping = {
            "student_table.json": "student_table",
            "dat_table.json": "dat_table",
            "report_dat_1.json": "report_dat_1",
            "report_lt_1.json": "report_lt_1",
            "report_cabin_1.json": "report_cabin_1",
            "dat_table_2.json": "dat_table_2",
            "lt_table_2.json": "lt_table_2",
            "cabin_table_2.json": "cabin_table_2",
        }
        
        for file_name, session_key in mapping.items():
            fpath = os.path.join(session_path, file_name)
            if os.path.exists(fpath):
                with open(fpath, 'r', encoding='utf-8') as f:
                    st.session_state[session_key] = json.load(f)
            else:
                st.session_state[session_key] = []
        
        # Auto save to current tables after load to persist on refresh
        save_student_table()
        save_dat_table()
        save_lt_table()
        save_cabin_table()
        save_dat_table_1()
        save_dat_table_2()
        save_lt_table_2()
        save_cabin_table_2()
        
        return True, f"✅ Đã khôi phục thành công khóa '{session_name}'!"
    except Exception as e:
        return False, f"❌ Lỗi khôi phục: {str(e)}"

def delete_backup_session(session_name):
    """Permanently deletes a saved khoa session folder."""
    try:
        import shutil
        session_path = os.path.join(KHOA_SESSIONS_DIR, session_name)
        if os.path.exists(session_path):
            shutil.rmtree(session_path)
            return True, f"✅ Đã xóa khóa '{session_name}'"
        return False, "❌ Không tìm thấy khóa để xóa"
    except Exception as e:
        return False, f"❌ Lỗi khi xóa: {str(e)}"


def clear_current_session_data():
    """Wipes all student/training data from the system (SQLite, current JSONs, and data.xlsx)."""
    try:
        # 1. Clear SQLite
        db_utils.clear_all_training_data()
        
        # 2. Reset JSON files
        current_files = [
            STUDENT_TABLE_FILE, DAT_TABLE_FILE, LT_TABLE_FILE, CABIN_TABLE_FILE,
            DAT_TABLE_1_FILE, DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE
        ]
        for fpath in current_files:
            if os.path.exists(fpath):
                with open(fpath, 'w', encoding='utf-8') as f:
                    json.dump([], f, ensure_ascii=False, indent=2)
        
        # 3. Delete data.xlsx
        if os.path.exists("data.xlsx"):
            os.remove("data.xlsx")
            
        # 4. Clear memory state
        st.session_state.student_table = []
        st.session_state.dat_table = []
        st.session_state.report_dat_1 = []
        st.session_state.report_lt_1 = []
        st.session_state.report_cabin_1 = []
        st.session_state.dat_table_2 = []
        st.session_state.lt_table_2 = []
        st.session_state.cabin_table_2 = []
        st.session_state.combined_df = None
        
        # Clear cache to ensure UI reads empty table
        st.cache_data.clear()
        
        return True, "✅ Toàn bộ dữ liệu hiện tại đã được làm mới về 0."
    except Exception as e:
        return False, f"❌ Lỗi khi xóa dữ liệu: {str(e)}"


def force_resync_all_files():
    """Xóa bỏ lịch sử import và thực hiện quy trình đồng bộ lại toàn bộ dữ liệu từ các thư mục."""
    try:
        # 1. Reset import history
        if os.path.exists(IMPORT_LOG_FILE):
            os.remove(IMPORT_LOG_FILE)
            
        # 2. Đồng bộ lại từ thư mục Dữ liệu
        success_dl, msg_dl = sync_from_du_lieu_folder()
        
        # 3. Đồng bộ lại các file trong uploaded_files
        uploaded_count = 0
        if os.path.exists(UPLOADED_FILES_DIR):
            files = [f for f in os.listdir(UPLOADED_FILES_DIR) if f.lower().endswith(('.xlsx', '.xls'))]
            for fn in files:
                fpath = os.path.join(UPLOADED_FILES_DIR, fn)
                try:
                    with open(fpath, 'rb') as f:
                        success, _ = process_excel_bytes_to_state(f.read(), fn)
                        if success: uploaded_count += 1
                except: continue
        
        # 4. Đảm bảo combined_df được build lại cuối cùng
        rebuild_combined_df()
        
        # 5. Cập nhật cache dropdowns
        refresh_dat_courses_from_db()
        
        # 6. Clear cache streamlit
        st.cache_data.clear()
        
        return True, f"🔄 Đã đồng bộ lại {uploaded_count} file từ kho lưu trữ và {msg_dl}"
    except Exception as e:
        return False, f"❌ Lỗi khi đồng bộ lại: {str(e)}"


