import streamlit as st
import pandas as pd
import os
import re
from io import BytesIO
import json
from ai_utils import get_openai_client

def extract_dat_data_from_excel(file, student_table=None):
    """Trích xuất dữ liệu từ file Excel DAT hoặc HTML với khả năng nhận diện khóa và tiêu đề thông minh."""
    try:
        if isinstance(file, str):
            if not os.path.exists(file): return [], None
            file_name = os.path.basename(file)
            with open(file, 'rb') as f: file_bytes = f.read()
        else:
            file.seek(0)
            file_bytes = file.read()
            file.seek(0)
            file_name = getattr(file, 'name', '')

        is_excel_ext = file_name.lower().endswith(('.xlsx', '.xls'))
        file_start = file_bytes[:1000].lower() # Tăng vùng nhận diện
        is_html_content = (b'<!doctype html' in file_start or (b'<html' in file_start and (b'<table' in file_start or b'<tr' in file_start)))

        selected_df = None
        selected_sheet = "Unknown"
        global_khoa = ""

        # 1. Trích xuất khóa từ tên file làm phương án dự phòng cuối cùng
        # Ví dụ: "BC 1 B01 K16.xls" -> "B01 K16"
        filename_khoa_match = re.search(r'([A-Z0-9]{2,}\s*K\d+)', file_name.upper())
        if filename_khoa_match:
            global_khoa = filename_khoa_match.group(1)

        if is_html_content:
            try:
                html_content = file_bytes.decode('utf-8', errors='ignore')
                dfs = pd.read_html(html_content, encoding='utf-8')
                if not dfs:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(html_content, 'html.parser')
                    tables = soup.find_all('table')
                    if tables:
                        table = max(tables, key=lambda t: len(t.find_all('tr')))
                        dfs = pd.read_html(str(table))
                
                if dfs:
                    selected_df = dfs[0].astype(str)
                    # Làm sạch .0 và bảo toàn số 0 ở đầu
                    for col in selected_df.columns:
                        selected_df[col] = selected_df[col].apply(clean_numeric_string)
                    selected_sheet = "HTML Table"
            except Exception as e:
                st.error(f"⚠️ Lỗi khi đọc file HTML: {str(e)}")
                return [], None
        elif is_excel_ext:
            engine = 'xlrd' if file_name.lower().endswith('.xls') else 'openpyxl'
            try:
                buffer = BytesIO(file_bytes)
                excel_file = pd.ExcelFile(buffer, engine=engine)
                selected_sheet = excel_file.sheet_names[0]
                for s in excel_file.sheet_names:
                    if 'DAT' in s.upper():
                        selected_sheet = s
                        break
                
                # Đọc thô (không header) để quét thông tin khóa và dòng tiêu đề
                # Cưỡng chế dtype=str để bảo toàn số 0 ở đầu ngay từ đầu
                raw_df = pd.read_excel(excel_file, sheet_name=selected_sheet, header=None, engine=engine, dtype=str)
                
                header_row_idx = 0
                found_header = False
                
                # Quét 30 dòng đầu
                for i, row in raw_df.head(30).iterrows():
                    row_str = " ".join(row.values).lower()
                    
                    # Tìm thông tin khóa học kiểu dòng tiêu đề (Khóa: 16)
                    khoa_match = re.search(r'(kho[aá]|kh\u00f2a)\s*:\s*([\w\s./-]+)', row_str)
                    if khoa_match:
                        detected_khoa = khoa_match.group(2).strip()
                        if len(detected_khoa) > 0 and len(detected_khoa) < 20: # Tránh lấy nguyên đoạn văn
                            # Nếu khóa chỉ là số "16", thử ghép với tiền tố từ tên file nếu có
                            if detected_khoa.isdigit() and filename_khoa_match:
                                prefix = filename_khoa_match.group(1).split('K')[0].strip()
                                global_khoa = f"{prefix} K{detected_khoa}"
                            else:
                                global_khoa = detected_khoa

                    # Tìm dòng bắt đầu dữ liệu (Tiêu đề cột)
                    # Cách 1: Tìm theo keyword tiêu chuẩn (bao gồm cả TCVN3/ABC)
                    if not found_header and any(k in row_str for k in ['tên học viên', 'họ và tên', 'ho va ten', 'tên hv', 'hoï vaø teän', 'hoï teän']):
                        header_row_idx = i
                        found_header = True
                    
                    # Cách 2: Đặc biệt cho file BC1 (Cột A là STT/Số TT)
                    elif not found_header and any(kw in filename.lower() for kw in ['báo cáo 1', 'bc 1', 'bc1']):
                        first_cell = str(row.iloc[0]).strip().lower()
                        if first_cell in ['stt', 'số tt', 'so tt', '1']:
                            header_row_idx = i
                            found_header = True
                
                # Đọc lại với header đúng và cưỡng chế kiểu chuỗi
                selected_df = pd.read_excel(excel_file, sheet_name=selected_sheet, header=header_row_idx, engine=engine, dtype=str)
            except Exception as e:
                st.error(f"⚠️ Lỗi khi đọc file Excel: {str(e)}")
                return [], None
        
        if selected_df is None or selected_df.empty:
            return [], selected_sheet

        # Column Mapping
        available_cols = list(selected_df.columns)
        df_cols_lower = {str(col).lower().strip(): col for col in available_cols}
        mapping = {}
        
        patterns = {
            'ten_hv': ['tên học viên', 'ten hoc vien', 'họ và tên', 'ho va ten', 'tên', 'ten', 'họ tên', 'ho ten', 'tên hv', 'hoten', 'hovaten', 'hoï vaø teän', 'hoï teän'],
            'ma_hv': ['mã học viên', 'ma hoc vien', 'mã hv', 'mshv', 'mã số', 'ma_hv', 'mahv', 'maõ hv', 'maõ hoïc vieân'],
            'nam_sinh': ['ngày sinh', 'năm sinh', 'ngay sinh', 'nam sinh', 'sinh năm', 'ngaysinh', 'birth', 'ngày tháng năm sinh', 'ngay thang nam sinh', 'namsinh', 'ngaøy sinh', 'ngaøy thaùng naêm sinh'],
            'cccd': ['cccd', 'cmnd', 'số cccd', 'so cccd', 'cmnd/cccd', 'so_cccd', 'socccd', 'số định danh', 'so dinh danh', 'soá cccd', 'soá cmnd', 'soá cccd/hc'],
            'khoa': ['khóa', 'khoa', 'khóa học', 'khoa hoc', 'mã khóa', 'mã khoá', 'khoahoc', 'khoùa']
        }
        
        # Thử khớp chính xác trước
        for key, p_list in patterns.items():
            for p in p_list:
                if p in df_cols_lower:
                    mapping[key] = df_cols_lower[p]
                    break
        
        # Thử khớp tương đối (nếu chưa có mapping)
        for key, p_list in patterns.items():
            if key not in mapping:
                for col_lower, col_orig in df_cols_lower.items():
                    # Nếu tên cột chứa một trong các keyword quan trọng
                    if any(p in col_lower for p in p_list):
                        mapping[key] = col_orig
                        break
        # Thử khớp tương đối (nếu chưa có mapping)
        for key, p_list in patterns.items():
            if key not in mapping:
                for col_lower, col_orig in df_cols_lower.items():
                    # Nếu tên cột chứa một trong các keyword quan trọng
                    if any(p in col_lower for p in p_list):
                        mapping[key] = col_orig
                        break


        # AI Mapping (giữ nguyên)
        client = get_openai_client()
        if client:
            try:
                with st.spinner("🤖 OpenAI đang đối chiếu cột..."):
                    prompt = f"Cột có sẵn: {', '.join(available_cols)}. Xác định cột: tong_km, tong_gio, dem. Trả về JSON: {{'tong_km': '...', 'tong_gio': '...', 'dem': '...'}}"
                    resp = client.chat.completions.create(
                        model="gpt-4o-mini",
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.1, response_format={"type": "json_object"}
                    )
                    ai_map = json.loads(resp.choices[0].message.content)
                    for k in ['tong_km', 'tong_gio', 'dem']:
                        if ai_map.get(k) in available_cols: mapping[k] = ai_map[k]
            except: pass

        fb_patterns = {
            'tong_km': ['tổng km', 'tong km', 'km', 'số km', 'tong_km', 'tongkm', 'toång km'],
            'tong_gio': ['tổng giờ', 'tong gio', 'giờ', 'gio', 'tong_gio', 'tonggio', 'toång giôø', 'toång gioø'],
            'dem': ['đêm', 'dem', 'tổng đêm', 'tong_dem', 'ñeâm', 'toång ñeâm']
        }
        for k, p_list in fb_patterns.items():
            if k not in mapping:
                for p in p_list:
                    if p in df_cols_lower:
                        mapping[k] = df_cols_lower[p]
                        break

        # Nếu không có cột khoa, sử dụng global_khoa đã tìm được từ tiêu đề hoặc tên file
        if 'khoa' not in mapping and global_khoa:
            mapping['khoa_value'] = global_khoa

        if not mapping.get('ten_hv') and not mapping.get('cccd'):
            st.warning(f"⚠️ File '{file_name}' không tìm thấy cột thông tin Học viên.")
            return [], selected_sheet

        # Row extraction
        dat_rows = []
        for _, row in selected_df.iterrows():
            row_data = {}
            for k in mapping:
                if k == 'khoa_value': continue
                col_name = mapping[k]
                val = row.get(col_name)
                
                if pd.notna(val):
                    # Làm sạch đặc biệt cho CCCD và Mã học viên
                    if k in ['cccd', 'ma_hv']:
                        row_data[k] = clean_numeric_string(val)
                    else:
                        row_data[k] = str(val).strip()
                else:
                    row_data[k] = ''
            
            # Xử lý khóa
            if 'khoa' in mapping:
                # Ưu tiên giá trị trong cột nếu có
                if not row_data.get('khoa') or row_data['khoa'] == '.':
                    row_data['khoa'] = global_khoa if global_khoa else ''
            else:
                row_data['khoa'] = global_khoa if global_khoa else ''

            # Chỉ thêm dòng nếu có tên hoặc CCCD
            if row_data.get('ten_hv') or row_data.get('cccd'):
                # Clean (Đủ) etc
                for k in ['tong_km', 'tong_gio', 'dem']:
                    if row_data.get(k): 
                        row_data[k] = re.sub(r'\s*\([^)]*\)\s*', '', str(row_data[k])).strip()
                dat_rows.append(row_data)
        
        return dat_rows, selected_sheet
    except Exception as e:
        import traceback
        error_detail = traceback.format_exc()
        st.error(f"⚠️ Lỗi hệ thống khi trích xuất: {str(e)}")
        # log to console for depth debug
        print(f"Extraction Error: {error_detail}")
        return [], None
def check_trang_thai_dat(khoa_code, tong_km, tong_gio, dem):
    """Checks completion status based on course and DAT stats with professional strict logic."""
    if not khoa_code: return 'Không đạt'
    try:
        # Convert values to floats cleanly
        km = float(re.sub(r'[^0-9.]', '', str(tong_km))) if str(tong_km).strip() and str(tong_km).strip() != '.' else 0
        def parse_h(s):
            s = str(s).lower().replace('h', ':').strip()
            if ':' in s:
                p = s.split(':')
                return float(p[0]) + (float(p[1])/60 if len(p)>1 and p[1] else 0)
            return float(s) if s and s != '.' else 0
        
        gio = parse_h(tong_gio)
        dem_h = parse_h(dem)
        
        k = str(khoa_code).upper().replace(' ', '').replace('-', '')
        
        # 1. Hạng B-C: 210km - 5h - 1h (đêm)
        if 'BC' in k:
            return 'Đạt' if km >= 210 and gio >= 5 and dem_h >= 1 else 'Không đạt'
            
        # 2. Hạng B01, B11: 710km - 12h - 2h (đêm)
        if 'B01' in k or 'B11' in k:
            return 'Đạt' if km >= 710 and gio >= 12 and dem_h >= 2 else 'Không đạt'
            
        # 3. Hạng C1: 825km - 24h - 1h30 (đêm)
        if 'C1' in k:
            return 'Đạt' if km >= 825 and gio >= 24 and dem_h >= 1.5 else 'Không đạt'
            
        # 4. Hạng B, B2: 810km - 20h - 2h (đêm)
        if 'B2' in k or (k.startswith('B') and 'BC' not in k and 'B01' not in k and 'B11' not in k):
            return 'Đạt' if km >= 810 and gio >= 20 and dem_h >= 2 else 'Không đạt'
            
        # 5. Hạng C: (Thường giống C1 hoặc quy chuẩn cũ)
        if k.startswith('C'):
            return 'Đạt' if km >= 825 and gio >= 24 and dem_h >= 1.5 else 'Không đạt'
            
        return 'Không đạt'
    except Exception as e:
        print(f"Status check error: {e}")
        return 'Không đạt'

def clean_numeric_string(val):
    """Loại bỏ phần .0 dư thừa từ pandas float conversion và giữ nguyên leading zeros."""
    if pd.isna(val): return ""
    s = str(val).strip()
    # Nếu là dạng float kết thúc bằng .0 (ví dụ "123.0")
    if s.endswith('.0'):
        s = s[:-2]
    return s

def normalize_cccd(cccd):
    if not cccd: return ""
    s = clean_numeric_string(cccd)
    return ''.join(c for c in s if c.isdigit())

def compare_cccd(c1, c2):
    n1, n2 = normalize_cccd(c1), normalize_cccd(c2)
    if not n1 or not n2: return False
    m = min(len(n1), len(n2))
    return n1[-m:] == n2[-m:]

def normalize_date(d):
    m = re.search(r'\d{4}', str(d))
    return m.group() if m else str(d).strip()

def map_khoa_from_dat_to_sheet1(dat_k, student_table):
    if not dat_k or not isinstance(dat_k, str): return ''
    k_list = list(set(str(r.get('Khoá', '')).strip() for r in student_table if r.get('Khoá')))
    m = re.search(r'K(\d+)', dat_k.upper())
    if not m: return ''
    kn = m.group(1)
    # Check simple matches
    for k in k_list:
        if kn in k.replace(' ', ''): return k
    return ''

def match_dat_record(dat_r, excel_r):
    from ai_utils import normalize_name
    if normalize_name(dat_r.get('Họ và tên')) != normalize_name(excel_r.get('ten_hv')): return False
    if str(dat_r.get('Mã khoá', '')).strip() != str(excel_r.get('khoa', '')).strip(): return False
    return True

def is_date_format(value):
    if pd.isna(value): return False
    v = str(value).strip()
    # Các pattern ngày tháng phổ biến
    patterns = [r'^\d{1,2}[/-]\d{1,2}[/-]\d{4}$', r'^\d{4}[/-]\d{1,2}[/-]\d{1,2}$', r'^\d{1,2}[/-]\d{1,2}[/-]\d{2}$']
    return any(re.match(p, v) for p in patterns)

def is_all_digits(value):
    if pd.isna(value): return False
    v = str(value).strip().replace('.', '').replace(',', '').replace(' ', '')
    return v.isdigit() and 9 <= len(v) <= 12

def normalize_file_name(name):
    if not name: return ""
    return str(name).replace(' ', '').replace('\t', '').replace('.', '').lower().strip()

def map_column_names(df):
    """Ánh xạ tên cột trong dataframe với tên cột chuẩn dựa trên tên và nội dung"""
    if df is None or df.empty: return {}
    cols = list(df.columns)
    mapping = {}
    
    col_keywords = {
        'ngày sinh': ['ngày sinh', 'ngay sinh', 'dob', 'sinh ngày', 'năm sinh'],
        'cccd': ['cccd', 'cmnd', 'định danh', 'số cmnd', 'căn cước'],
        'địa chỉ': ['địa chỉ', 'dia chi', 'address', 'nơi ở', 'quê quán'],
        'thầy': ['thầy', 'giáo viên', 'instructor', 'gv', 'giảng viên']
    }
    
    sample_df = df.head(100)
    
    # 1. Match by name
    for key, keywords in col_keywords.items():
        for col in cols:
            if col in ['Nguồn_File', 'Sheet']: continue
            if any(k in str(col).lower() for k in keywords):
                mapping[key] = col
                break
    
    # 2. Match by content if still missing
    if 'ngày sinh' not in mapping:
        for col in cols:
            if col in ['Nguồn_File', 'Sheet']: continue
            if sample_df[col].apply(is_date_format).sum() > len(sample_df) * 0.3:
                mapping['ngày sinh'] = col
                break
    
    if 'cccd' not in mapping:
        for col in cols:
            if col in ['Nguồn_File', 'Sheet', mapping.get('ngày sinh')]: continue
            if sample_df[col].apply(is_all_digits).sum() > len(sample_df) * 0.5:
                mapping['cccd'] = col
                break
                
    return mapping

def is_valid_excel_file(fb, fn=''):
    if not fb or len(fb) < 4: return False
    if fn.lower().endswith(('.xlsx', '.xls')):
        start = fb[:500].lower()
        if b'<!doctype html' in start or (b'<html' in start and b'<table' in start): return False
        return True
    return fb[:2] == b'PK' or fb[:4] == b'\xD0\xCF\x11\xE0'

def export_to_excel(df_info, df_dat=None, filename_prefix="export"):
    """Xuất DataFrame sang file Excel bytes chuyên nghiệp với 1 hoặc 2 sheet."""
    try:
        output = BytesIO()
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            # Sheet 1: Thông tin học viên
            df_info.to_excel(writer, index=False, sheet_name='Thông tin học viên')
            workbook = writer.book
            
            # Format chuẩn
            header_format = workbook.add_format({
                'bold': True, 'text_wrap': True, 'valign': 'vcenter', 'align': 'center',
                'fg_color': '#D7E4BC', 'border': 1, 'font_name': 'Arial', 'font_size': 11
            })
            cell_format = workbook.add_format({
                'border': 1, 'valign': 'vcenter', 'align': 'left', 'font_name': 'Arial', 'font_size': 10
            })
            
            def apply_format(ws, df):
                for col_num, value in enumerate(df.columns.values):
                    ws.write(0, col_num, value, header_format)
                    column_len = df[value].astype(str).str.len().max()
                    column_len = max(column_len, len(value)) + 2
                    ws.set_column(col_num, col_num, min(column_len, 50), cell_format)

            ws_info = writer.sheets['Thông tin học viên']
            apply_format(ws_info, df_info)
            
            # Sheet 2: Báo cáo DAT (Nếu có)
            if df_dat is not None and not df_dat.empty:
                df_dat.to_excel(writer, index=False, sheet_name='Báo cáo DAT')
                ws_dat = writer.sheets['Báo cáo DAT']
                apply_format(ws_dat, df_dat)
                
        return output.getvalue()
    except Exception as e:
        import traceback
        st.error(f"Lỗi khi xuất Excel: {e}")
        print(traceback.format_exc())
        return None

def export_to_csv(df):
    """Xuất DataFrame sang file CSV bytes."""
    try:
        return df.to_csv(index=False).encode('utf-8-sig')
    except Exception as e:
        st.error(f"Lỗi khi xuất CSV: {e}")
        return None

def export_combined_report_excel(tables_dict, report_date=None, khoa_ghep=""):
    """Xuất báo cáo tổng hợp với 6 sheet và định dạng cực kỳ chính xác."""
    try:
        output = BytesIO()
        if not report_date:
            from datetime import datetime
            report_date = datetime.now().strftime("%d/%m/%Y")
            
        with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
            workbook = writer.book
            
            # --- Định dạng ---
            title_format = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'font_size': 14, 'font_name': 'Arial'})
            date_format = workbook.add_format({'italic': True, 'align': 'center', 'valign': 'vcenter', 'font_size': 10, 'font_name': 'Arial'})
            header_format = workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'border': 1, 'text_wrap': True, 'fg_color': '#D7E4BC', 'font_name': 'Arial', 'font_size': 12})
            cell_format = workbook.add_format({'border': 1, 'align': 'center', 'valign': 'vcenter', 'text_wrap': True, 'font_name': 'Arial', 'font_size': 11})
            name_format = workbook.add_format({'border': 1, 'align': 'left', 'valign': 'vcenter', 'text_wrap': True, 'font_name': 'Arial', 'font_size': 11})
            
            # Helper function to write sheets
            def write_dat_sheet(sheet_name, data):
                ws = workbook.add_worksheet(sheet_name)
                widths = [5.86, 25.14, 29.86, 14.0, 33.71, 21.71, 22.29, 13.71, 9.14]
                for i, w in enumerate(widths): ws.set_column(i, i, w)
                
                ws.set_row(1, 18) # Row 2 height
                ws.merge_range('B2:H2', f"BÁO CÁO KẾT QUẢ ĐÀO TẠO THỰC HÀNH LÁI XE TRÊN ĐƯỜNG CỦA KHÓA GHÉP {khoa_ghep}", title_format)
                ws.merge_range('D3:F3', f"( Ngày báo cáo: {report_date} )", date_format)
                
                ws.set_row(4, 15.75)
                ws.set_row(5, 36)
                ws.merge_range('A5:A6', 'STT', header_format)
                ws.merge_range('B5:B6', 'HỌ VÀ TÊN', header_format)
                ws.merge_range('C5:C6', 'MÃ HỌC VIÊN', header_format)
                ws.merge_range('D5:D6', 'NGÀY SINH', header_format)
                ws.merge_range('E5:E6', 'MÃ KHÓA\nHỌC', header_format)
                ws.merge_range('F5:G5', 'ĐÀO TẠO THỰC HÀNH\nTRÊN ĐƯỜNG GIAO THÔNG', header_format)
                ws.write('F6', 'THỜI GIAN', header_format)
                ws.write('G6', 'QUÃNG ĐƯỜNG', header_format)
                ws.merge_range('H5:H6', 'GHI CHÚ', header_format)
                
                row_idx = 6
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Họ và tên', ''), name_format)
                    ws.write(row_idx, 2, row.get('Mã học viên', ''), cell_format)
                    ws.write(row_idx, 3, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Mã khoá', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 5, row.get('Tổng giờ', ''), cell_format)
                    ws.write(row_idx, 6, row.get('Tổng km', ''), cell_format)
                    ws.write(row_idx, 7, '', cell_format)
                    row_idx += 1

            def write_lt_sheet(sheet_name, data):
                ws = workbook.add_worksheet(sheet_name)
                # Exact widths from analysis
                ws.set_column('A:A', 6.0)
                ws.set_column('B:B', 32.43)
                ws.set_column('C:C', 24.86)
                ws.set_column('D:D', 14.71)
                ws.set_column('E:E', 7.86)
                ws.set_column('F:S', 8.57) # Most point/status cols
                ws.set_column('T:T', 21.71)
                
                ws.merge_range('D1:O1', f"BÁO CÁO KẾT QUẢ HOÀN THÀNH ĐÀO TẠO LÝ THUYẾT TỪ XA CỦA KHÓA GHÉP {khoa_ghep}", title_format)
                ws.merge_range('H2:M2', f"( Ngày báo cáo: {report_date} )", date_format)
                
                # Complex Header (Rows 4-8) - Indexed 3-7 in xlsxwriter
                ws.merge_range(3, 0, 7, 0, 'STT', header_format)
                ws.merge_range(3, 1, 7, 1, 'Khóa', header_format)
                ws.merge_range(3, 2, 7, 2, 'Tên', header_format)
                ws.merge_range(3, 3, 7, 3, 'Ngày sinh', header_format)
                ws.merge_range(3, 4, 3, 19, 'Tiến độ chương trình đào tạo', header_format)
                ws.merge_range(4, 4, 4, 19, 'Bảng điểm', header_format)
                
                ws.merge_range(5, 4, 7, 4, 'Trạng\nthái', header_format)
                ws.merge_range(5, 5, 5, 6, 'Đạo đức\n VHGT\n PCCC', header_format)
                ws.merge_range(5, 7, 5, 8, 'Kỹ thuật\nlái xe, kt nâng hạng', header_format)
                ws.merge_range(5, 9, 5, 10, 'Cấu tạo \nsửa chữa', header_format)
                ws.merge_range(5, 11, 5, 16, 'Pháp luật \nGTĐB', header_format)
                ws.merge_range(5, 17, 5, 18, 'Mô phỏng', header_format)
                ws.merge_range(5, 19, 7, 19, 'Thời gian đạt', header_format)
                
                # Labels for Points/Status
                for c in [5, 7, 9, 17]:
                    ws.merge_range(6, c, 7, c, 'Điểm', header_format)
                    ws.merge_range(6, c+1, 7, c+1, 'Trạng \nthái', header_format)
                
                # Specialized Pháp luật
                ws.merge_range(6, 11, 6, 12, 'PL1 \nLuật trật tự', header_format)
                ws.merge_range(6, 13, 6, 14, 'PL2 \nBiển báo', header_format)
                ws.merge_range(6, 15, 6, 16, 'PL3 \nXử lý THGT', header_format)
                for c in [11, 13, 15]:
                    ws.write(7, c, 'Điểm', header_format)
                    ws.write(7, c+1, 'Trạng \nthái', header_format)
                
                # Data rows starting from Row 9 (Idx 8)
                row_idx = 8
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Mã khoá', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 2, row.get('Tên', ''), name_format)
                    ws.write(row_idx, 3, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Trạng thái', 'Đạt'), cell_format)
                    # Point/Status columns
                    ws.write(row_idx, 5, row.get('Điểm Đạo đức', '10'), cell_format)
                    ws.write(row_idx, 6, row.get('Trạng thái Đạo đức', 'Đạt'), cell_format)
                    ws.write(row_idx, 7, row.get('Điểm Kỹ thuật', '10'), cell_format)
                    ws.write(row_idx, 8, row.get('Trạng thái Kỹ thuật', 'Đạt'), cell_format)
                    ws.write(row_idx, 9, row.get('Điểm Cấu tạo', '10'), cell_format)
                    ws.write(row_idx, 10, row.get('Trạng thái Cấu tạo', 'Đạt'), cell_format)
                    ws.write(row_idx, 11, row.get('Điểm PL1', '10'), cell_format)
                    ws.write(row_idx, 12, row.get('Trạng thái PL1', 'Đạt'), cell_format)
                    ws.write(row_idx, 13, row.get('Điểm PL2', '10'), cell_format)
                    ws.write(row_idx, 14, row.get('Trạng thái PL2', 'Đạt'), cell_format)
                    ws.write(row_idx, 15, row.get('Điểm PL3', '10'), cell_format)
                    ws.write(row_idx, 16, row.get('Trạng thái PL3', 'Đạt'), cell_format)
                    ws.write(row_idx, 17, row.get('Điểm Mô phỏng', '10'), cell_format)
                    ws.write(row_idx, 18, row.get('Trạng thái Mô phỏng', 'Đạt'), cell_format)
                    ws.write(row_idx, 19, row.get('Thời gian đạt', ''), cell_format)
                    row_idx += 1

            def write_cabin_sheet(sheet_name, data):
                ws = workbook.add_worksheet(sheet_name)
                # Widths: 5.57, 23.29, 12.86, 17.57, 34.86, 12.43, 16.43, 22.71
                widths = [5.57, 23.29, 12.86, 17.57, 34.86, 12.43, 16.43, 22.71]
                for i, w in enumerate(widths): ws.set_column(i, i, w)
                
                ws.merge_range('B3:H3', f"BÁO CÁO KẾT QUẢ ĐÀO TẠO LÁI XE TRÊN CABIN MÔ PHỎNG CỦA KHÓA GHÉP {khoa_ghep}", title_format)
                ws.merge_range('C4:F4', f"( Ngày báo cáo: {report_date} )", date_format)
                
                header_cabin = ['STT', 'HỌ VÀ TÊN', 'NGÀY SINH', 'CCCD', 'KHÓA', 'GIỜ HỌC', 'SỐ BÀI HỌC', 'GHI CHÚ']
                for col, text in enumerate(header_cabin):
                    ws.write(6, col, text, header_format)
                    
                row_idx = 7
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Họ và tên', ''), name_format)
                    ws.write(row_idx, 2, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 3, row.get('CCCD', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Mã khoá', '') or row.get('KHÓA', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 5, row.get('GIỜ HỌC', '3h00'), cell_format)
                    ws.write(row_idx, 6, row.get('SỐ BÀI HỌC', '8'), cell_format)
                    ws.write(row_idx, 7, row.get('GHI CHÚ', 'Đáp ứng quy định'), cell_format)
                    row_idx += 1

            # Execute writing for all 6 sheets
            write_dat_sheet('DAT (1)', tables_dict.get('dat_1', []))
            write_lt_sheet('LT(1)', tables_dict.get('lt_1', []))
            write_cabin_sheet('Cabin(1)', tables_dict.get('cabin_1', []))
            
            # Specific titles for Series (2)
            dat2_title = f"BÁO CÁO KẾT QUẢ ĐÀO TẠO THỰC HÀNH LÁI XE TRÊN ĐƯỜNG GIAO THÔNG THEO DANH SÁCH HỌC VIÊN ĐƯỢC CẤP GIẤY XÁC NHẬN HOÀN THÀNH KHÓA ĐÀO TẠO GHÉP {khoa_ghep}"
            lt2_title = f"BÁO CÁO KẾT QUẢ ĐÀO TẠO LÝ THUYẾT TỪ XA THEO DANH SÁCH HỌC VIÊN ĐƯỢC CẤP GIẤY XÁC NHẬN HOÀN THÀNH KHÓA ĐÀO TẠO GHÉP {khoa_ghep}"
            cab2_title = f"BÁO CÁO KẾT QUẢ ĐÀO TẠO CABIN MÔ PHỎNG THEO DANH SÁCH HỌC VIÊN ĐƯỢC CẤP GIẤY XÁC NHẬN HOÀN THÀNH KHÓA ĐÀO TẠO GHÉP {khoa_ghep}"

            def write_dat_sheet_v2(sheet_name, data, title):
                ws = workbook.add_worksheet(sheet_name)
                widths = [5.86, 25.14, 29.86, 14.0, 33.71, 21.71, 22.29, 13.71, 9.14]
                for i, w in enumerate(widths): ws.set_column(i, i, w)
                ws.set_row(1, 45) # Higher row for long title
                ws.merge_range('B2:H2', title, workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'font_size': 12, 'font_name': 'Arial', 'text_wrap': True}))
                ws.merge_range('D3:F3', f"( Ngày báo cáo: {report_date} )", date_format)
                ws.set_row(4, 15.75)
                ws.set_row(5, 36)
                ws.merge_range('A5:A6', 'STT', header_format)
                ws.merge_range('B5:B6', 'HỌ VÀ TÊN', header_format)
                ws.merge_range('C5:C6', 'MÃ HỌC VIÊN', header_format)
                ws.merge_range('D5:D6', 'NGÀY SINH', header_format)
                ws.merge_range('E5:E6', 'MÃ KHÓA\nHỌC', header_format)
                ws.merge_range('F5:G5', 'ĐÀO TẠO THỰC HÀNH\nTRÊN ĐƯỜNG GIAO THÔNG', header_format)
                ws.write('F6', 'THỜI GIAN', header_format)
                ws.write('G6', 'QUÃNG ĐƯỜNG', header_format)
                ws.merge_range('H5:H6', 'GHI CHÚ', header_format)
                row_idx = 6
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Họ và tên', ''), name_format)
                    ws.write(row_idx, 2, row.get('Mã học viên', ''), cell_format)
                    ws.write(row_idx, 3, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Mã khoá', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 5, row.get('Tổng giờ', ''), cell_format)
                    ws.write(row_idx, 6, row.get('Tổng km', ''), cell_format)
                    ws.write(row_idx, 7, '', cell_format)
                    row_idx += 1

            def write_lt_sheet_v2(sheet_name, data, title):
                ws = workbook.add_worksheet(sheet_name)
                ws.set_column('A:A', 6.0)
                ws.set_column('B:B', 32.43)
                ws.set_column('C:C', 24.86)
                ws.set_column('D:D', 14.71)
                ws.set_column('E:E', 7.86)
                ws.set_column('F:S', 8.57)
                ws.set_column('T:T', 21.71)
                ws.set_row(0, 45)
                ws.merge_range('D1:O1', title, workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'font_size': 12, 'font_name': 'Arial', 'text_wrap': True}))
                ws.merge_range('F2:L2', f"( Ngày báo cáo: {report_date} )", date_format)
                ws.merge_range(3, 0, 7, 0, 'STT', header_format)
                ws.merge_range(3, 1, 7, 1, 'Khóa', header_format)
                ws.merge_range(3, 2, 7, 2, 'Tên', header_format)
                ws.merge_range(3, 3, 7, 3, 'Ngày sinh', header_format)
                ws.merge_range(3, 4, 3, 19, 'Tiến độ chương trình đào tạo', header_format)
                ws.merge_range(4, 4, 4, 19, 'Bảng điểm', header_format)
                ws.merge_range(5, 4, 7, 4, 'Trạng\nthái', header_format)
                ws.merge_range(5, 5, 5, 6, 'Đạo đức\n VHGT\n PCCC', header_format)
                ws.merge_range(5, 7, 5, 8, 'Kỹ thuật\nlái xe, kt nâng hạng', header_format)
                ws.merge_range(5, 9, 5, 10, 'Cấu tạo \nsửa chữa', header_format)
                ws.merge_range(5, 11, 5, 16, 'Pháp luật \nGTĐB', header_format)
                ws.merge_range(5, 17, 5, 18, 'Mô phỏng', header_format)
                ws.merge_range(5, 19, 7, 19, 'Thời gian đạt', header_format)
                for c in [5, 7, 9, 17]:
                    ws.merge_range(6, c, 7, c, 'Điểm', header_format)
                    ws.merge_range(6, c+1, 7, c+1, 'Trạng \nthái', header_format)
                ws.merge_range(6, 11, 6, 12, 'PL1 \nLuật trật tự', header_format)
                ws.merge_range(6, 13, 6, 14, 'PL2 \nBiển báo', header_format)
                ws.merge_range(6, 15, 6, 16, 'PL3 \nXử lý THGT', header_format)
                for c in [11, 13, 15]:
                    ws.write(7, c, 'Điểm', header_format)
                    ws.write(7, c+1, 'Trạng \nthái', header_format)
                row_idx = 8
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Mã khoá', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 2, row.get('Tên', ''), name_format)
                    ws.write(row_idx, 3, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Trạng thái', 'Đạt'), cell_format)
                    ws.write(row_idx, 5, row.get('Điểm Đạo đức', '10'), cell_format)
                    ws.write(row_idx, 6, row.get('Trạng thái Đạo đức', 'Đạt'), cell_format)
                    ws.write(row_idx, 7, row.get('Điểm Kỹ thuật', '10'), cell_format)
                    ws.write(row_idx, 8, row.get('Trạng thái Kỹ thuật', 'Đạt'), cell_format)
                    ws.write(row_idx, 9, row.get('Điểm Cấu tạo', '10'), cell_format)
                    ws.write(row_idx, 10, row.get('Trạng thái Cấu tạo', 'Đạt'), cell_format)
                    ws.write(row_idx, 11, row.get('Điểm PL1', '10'), cell_format)
                    ws.write(row_idx, 12, row.get('Trạng thái PL1', 'Đạt'), cell_format)
                    ws.write(row_idx, 13, row.get('Điểm PL2', '10'), cell_format)
                    ws.write(row_idx, 14, row.get('Trạng thái PL2', 'Đạt'), cell_format)
                    ws.write(row_idx, 15, row.get('Điểm PL3', '10'), cell_format)
                    ws.write(row_idx, 16, row.get('Trạng thái PL3', 'Đạt'), cell_format)
                    ws.write(row_idx, 17, row.get('Điểm Mô phỏng', '10'), cell_format)
                    ws.write(row_idx, 18, row.get('Trạng thái Mô phỏng', 'Đạt'), cell_format)
                    ws.write(row_idx, 19, row.get('Thời gian đạt', ''), cell_format)
                    row_idx += 1

            def write_cabin_sheet_v2(sheet_name, data, title):
                ws = workbook.add_worksheet(sheet_name)
                widths = [5.57, 23.29, 12.86, 17.57, 34.86, 12.43, 16.43, 22.71]
                for i, w in enumerate(widths): ws.set_column(i, i, w)
                ws.set_row(1, 45)
                ws.merge_range('B2:H2', title, workbook.add_format({'bold': True, 'align': 'center', 'valign': 'vcenter', 'font_size': 12, 'font_name': 'Arial', 'text_wrap': True}))
                ws.merge_range('C3:F3', f"( Ngày báo cáo: {report_date} )", date_format)
                header_cabin = ['STT', 'HỌ VÀ TÊN', 'NGÀY SINH', 'CCCD', 'KHÓA', 'GIỜ HỌC', 'SỐ BÀI HỌC', 'GHI CHÚ']
                for col, text in enumerate(header_cabin):
                    ws.write(4, col, text, header_format)
                row_idx = 5
                for i, row in enumerate(data):
                    ws.write(row_idx, 0, i + 1, cell_format)
                    ws.write(row_idx, 1, row.get('Họ và tên', ''), name_format)
                    ws.write(row_idx, 2, row.get('Ngày sinh', ''), cell_format)
                    ws.write(row_idx, 3, row.get('CCCD', ''), cell_format)
                    ws.write(row_idx, 4, row.get('Mã khoá', '') or row.get('KHÓA', '') or row.get('Khóa', ''), cell_format)
                    ws.write(row_idx, 5, row.get('GIỜ HỌC', '3h00'), cell_format)
                    ws.write(row_idx, 6, row.get('SỐ BÀI HỌC', '8'), cell_format)
                    ws.write(row_idx, 7, row.get('GHI CHÚ', 'Đáp ứng quy định'), cell_format)
                    row_idx += 1

            # Series (2) Exports
            write_dat_sheet_v2('DAT (2)', tables_dict.get('dat_2', []), dat2_title)
            write_lt_sheet_v2('LT (2)', tables_dict.get('lt_2', []), lt2_title)
            write_cabin_sheet_v2('Cabin (2)', tables_dict.get('cabin_2', []), cab2_title)
                
        return output.getvalue()
    except Exception as e:
        import traceback
        st.error(f"Lỗi khi xuất báo cáo tổng hợp: {e}\n{traceback.format_exc()}")
        return None
def process_student_sheet(df):
    """Xử lý DataFrame sheet Học viên và trả về danh sách dict chuẩn hóa."""
    if df is None or df.empty: return []
    df_cols_lower = {str(col).lower().strip(): col for col in df.columns}
    patterns = {
        'Họ và tên': ['họ và tên', 'ho va ten', 'tên học viên', 'tên hv', 'hoï vaø teän'],
        'Ngày sinh': ['ngày sinh', 'ngay sinh', 'năm sinh', 'sinh năm', 'ngaøy sinh'],
        'CCCD': ['cccd', 'cmnd', 'số cccd', 'số định danh', 'soá cccd'],
        'Địa chỉ': ['địa chỉ', 'địa chỉ thường trú', 'nơi cư trú', 'trú quán', 'nôi cö truù'],
        'Thầy': ['thầy', 'giáo viên', 'giao vien', 'hướng dẫn', 'giaùo vieân']
    }
    mapping = {}
    for key, p_list in patterns.items():
        for p in p_list:
            if p in df_cols_lower:
                mapping[key] = df_cols_lower[p]
                break
        if key not in mapping:
            for col_lower, col_orig in df_cols_lower.items():
                if any(p in col_lower for p in p_list):
                    mapping[key] = col_orig
                    break
    results = []
    for _, row in df.iterrows():
        entry = {}
        for target_key, source_col in mapping.items():
            val = row.get(source_col)
            if pd.notna(val): entry[target_key] = str(val).strip().replace('.0', '')
            else: entry[target_key] = ''
        if entry.get('CCCD') or entry.get('Họ và tên'): results.append(entry)
    return results

def process_dat_sheet(df):
    """Xử lý DataFrame sheet DAT và trả về danh sách dict chuẩn hóa."""
    if df is None or df.empty: return []
    df_cols_lower = {str(col).lower().strip(): col for col in df.columns}
    patterns = {
        'Họ và tên': ['họ và tên', 'ho va ten', 'tên học viên', 'hoï vaø teän'],
        'Mã học viên': ['mã học viên', 'ma hoc vien', 'mã hv', 'maõ hv'],
        'CCCD': ['cccd', 'cmnd', 'số cccd', 'soá cccd'],
        'Ngày sinh': ['ngày sinh', 'ngay sinh', 'ngaøy sinh'],
        'Tổng km': ['tổng km', 'tong km', 'km', 'toång km'],
        'Tổng giờ': ['tổng giờ', 'tong gio', 'giờ', 'toång giôø'],
        'Đêm': ['đêm', 'dem', 'ñeâm'],
        'Khóa': ['khóa', 'khoa', 'khóa học', 'khoùa']
    }
    mapping = {}
    for key, p_list in patterns.items():
        for p in p_list:
            if p in df_cols_lower:
                mapping[key] = df_cols_lower[p]
                break
        if key not in mapping:
            for col_lower, col_orig in df_cols_lower.items():
                if any(p in col_lower for p in p_list):
                    mapping[key] = col_orig
                    break
    results = []
    for _, row in df.iterrows():
        entry = {}
        for target_key, source_col in mapping.items():
            val = row.get(source_col)
            if pd.notna(val): entry[target_key] = str(val).strip().replace('.0', '')
            else: entry[target_key] = ''
        if entry.get('CCCD') or entry.get('Họ và tên'):
            for num_col in ['Tổng km', 'Tổng giờ', 'Đêm']:
                if num_col in entry:
                    try: entry[num_col] = str(float(entry[num_col])).replace('.0', '')
                    except: entry[num_col] = '0'
            results.append(entry)
    return results
