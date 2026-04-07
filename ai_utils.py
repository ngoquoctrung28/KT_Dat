import streamlit as st
import pandas as pd
import re
import json
import os
import unicodedata

def normalize_nfc(s):
    """Chuẩn hóa chuỗi sang NFC (thành phần ký tự kết hợp thành một ký tự duy nhất)"""
    if not s: return ""
    return unicodedata.normalize('NFC', str(s))

def remove_accents(s):
    """Loại bỏ dấu tiếng Việt để so sánh chuỗi linh hoạt hơn"""
    if not s: return ""
    s = normalize_nfc(str(s))
    s = s.replace('à', 'a').replace('á', 'a').replace('ả', 'a').replace('ã', 'a').replace('ạ', 'a')
    s = s.replace('ă', 'a').replace('ằ', 'a').replace('ắ', 'a').replace('ẳ', 'a').replace('ẵ', 'a').replace('ặ', 'a')
    s = s.replace('â', 'a').replace('ầ', 'a').replace('ấ', 'a').replace('ẩ', 'a').replace('ẫ', 'a').replace('ậ', 'a')
    s = s.replace('è', 'e').replace('é', 'e').replace('ẻ', 'e').replace('ẽ', 'e').replace('ẹ', 'e')
    s = s.replace('ê', 'e').replace('ề', 'e').replace('ế', 'e').replace('ể', 'e').replace('ễ', 'e').replace('ệ', 'e')
    s = s.replace('ì', 'i').replace('í', 'i').replace('ỉ', 'i').replace('ĩ', 'i').replace('ị', 'i')
    s = s.replace('ò', 'o').replace('ó', 'o').replace('ỏ', 'o').replace('õ', 'o').replace('ọ', 'o')
    s = s.replace('ô', 'o').replace('ồ', 'o').replace('ố', 'o').replace('ổ', 'o').replace('ỗ', 'o').replace('ộ', 'o')
    s = s.replace('ơ', 'o').replace('ờ', 'o').replace('ớ', 'o').replace('ở', 'o').replace('ỡ', 'o').replace('ợ', 'o')
    s = s.replace('ù', 'u').replace('ú', 'u').replace('ủ', 'u').replace('ũ', 'u').replace('ụ', 'u')
    s = s.replace('ư', 'u').replace('ừ', 'u').replace('ứ', 'u').replace('ử', 'u').replace('ữ', 'u').replace('ự', 'u')
    s = s.replace('ỳ', 'y').replace('ý', 'y').replace('ỷ', 'y').replace('ỹ', 'y').replace('ỵ', 'y')
    s = s.replace('đ', 'd')
    s = s.replace('À', 'A').replace('Á', 'A').replace('Ả', 'A').replace('Ã', 'A').replace('Ạ', 'A')
    s = s.replace('Ă', 'A').replace('Ằ', 'A').replace('Ắ', 'A').replace('Ẳ', 'A').replace('Ẵ', 'A').replace('Ặ', 'A')
    s = s.replace('Â', 'A').replace('Ầ', 'A').replace('Ấ', 'A').replace('Ẩ', 'A').replace('Ẫ', 'A').replace('Ậ', 'A')
    s = s.replace('È', 'E').replace('É', 'E').replace('Ẻ', 'E').replace('Ẽ', 'E').replace('Ẹ', 'E')
    s = s.replace('Ê', 'E').replace('Ề', 'E').replace('Ế', 'E').replace('Ể', 'E').replace('Ễ', 'E').replace('Ệ', 'E')
    s = s.replace('Ì', 'I').replace('Í', 'I').replace('Ỉ', 'I').replace('Ĩ', 'I').replace('Ị', 'I')
    s = s.replace('Ò', 'O').replace('Ó', 'O').replace('Ỏ', 'O').replace('Õ', 'O').replace('Ọ', 'O')
    s = s.replace('Ô', 'O').replace('Ồ', 'O').replace('Ố', 'O').replace('Ổ', 'O').replace('Ỗ', 'O').replace('Ộ', 'O')
    s = s.replace('Ơ', 'O').replace('Ờ', 'O').replace('Ớ', 'O').replace('Ở', 'O').replace('Ỡ', 'O').replace('Ợ', 'O')
    s = s.replace('Ù', 'U').replace('Ú', 'U').replace('Ủ', 'U').replace('Ũ', 'U').replace('Ụ', 'U')
    s = s.replace('Ư', 'U').replace('Ừ', 'U').replace('Ứ', 'U').replace('Ử', 'U').replace('Ữ', 'U').replace('Ự', 'U')
    s = s.replace('Ỳ', 'Y').replace('Ý', 'Y').replace('Ỷ', 'Y').replace('Ỹ', 'Y').replace('Ỵ', 'Y')
    s = s.replace('Đ', 'D')
    return s

def normalize_name(name):
    """Chuẩn hóa tên để so sánh - không phân biệt hoa thường, loại bỏ khoảng trắng thừa, chuẩn hóa NFC"""
    if not name:
        return ''
    name_str = normalize_nfc(str(name)).strip()
    name_str = re.sub(r'\s+', ' ', name_str)
    return name_str.lower()

def normalize_name_robust(name):
    """Chuẩn hóa tên cực bộ: lowercase, không dấu, không đầu mục số"""
    if not name: return ''
    n = str(name).strip().lower()
    # Loại bỏ đầu mục kiểu "1. ", "01. ", "1/ " ...
    n = re.sub(r'^[0-9./-]+\s*', '', n)
    # Loại bỏ khoảng trắng thừa
    n = re.sub(r'\s+', ' ', n)
    # Loại bỏ dấu
    return remove_accents(n).strip()

def get_openai_client():
    """Lấy OpenAI client với API key từ secrets hoặc session state"""
    try:
        import openai
    except ImportError:
        return None
    
    # Try to get API key from session state or secrets
    api_key = st.session_state.get("openai_api_key")
    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY")
        except:
            pass
            
    if api_key:
        try:
            return openai.OpenAI(api_key=api_key)
        except:
            return None
    return None

def normalize_name_with_ai(name, client=None):
    """Chuẩn hóa tên sử dụng OpenAI để xử lý các biến thể tên thông minh hơn"""
    if not name: return ''
    normalized = normalize_name(name)
    if not client: return normalized
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Bạn là một chuyên gia xử lý tên người Việt Nam. Nhiệm vụ của bạn là chuẩn hóa tên: loại bỏ khoảng trắng thừa, chuẩn hóa dấu câu, và trả về tên đã được chuẩn hóa. Chỉ trả về tên đã chuẩn hóa, không giải thích gì thêm."},
                {"role": "user", "content": f"Chuẩn hóa tên sau: {name}"}
            ],
            temperature=0.1, max_tokens=50
        )
        ai_normalized = response.choices[0].message.content.strip().lower()
        return re.sub(r'\s+', ' ', ai_normalized)
    except:
        return normalized

def fuzzy_match_names_with_ai(name1, name2, client=None):
    """Sử dụng OpenAI để kiểm tra xem hai tên có phải là cùng một người không"""
    if not name1 or not name2: return False
    if normalize_name(name1) == normalize_name(name2): return True
    if not client: return False
    
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "Bạn là một chuyên gia xử lý tên người Việt Nam. Nhiệm vụ của bạn là xác định xem hai tên có phải là cùng một người không. Chỉ trả về 'YES' nếu là cùng một người, 'NO' nếu không phải."},
                {"role": "user", "content": f"Tên 1: {name1}\nTên 2: {name2}\nHai tên này có phải cùng một người không?"}
            ],
            temperature=0.1, max_tokens=10
        )
        return response.choices[0].message.content.strip().upper().startswith('YES')
    except:
        return False

def deduplicate_student_table(student_table):
    """Loại bỏ trùng lặp trong bảng học viên - ưu tiên CCCD"""
    if not student_table: return []
    
    unique_cccd = {} # cccd -> row
    unique_name_khoa = {} # (name, khoa) -> row
    
    from excel_processor import normalize_cccd
    
    for row in student_table:
        if not isinstance(row, dict): continue
        cccd = normalize_cccd(row.get('CCCD', ''))
        name = normalize_name(row.get('Họ và tên', ''))
        khoa = str(row.get('Khoá', '')).strip()
        
        # Determine the "quality" of the row to keep the best one
        quality = sum(1 for k in ['Mã học viên', 'CCCD', 'Ngày sinh', 'Địa chỉ', 'Thầy'] if str(row.get(k, '')).strip() and str(row.get(k, '')).strip().lower() != 'nan')
        
        if cccd:
            if cccd not in unique_cccd or quality > unique_cccd[cccd]['_quality']:
                row['_quality'] = quality
                unique_cccd[cccd] = row
        elif name and khoa:
            key = (name, khoa)
            if key not in unique_name_khoa or quality > unique_name_khoa[key]['_quality']:
                row['_quality'] = quality
                unique_name_khoa[key] = row
    
    # Merge results, prioritizing CCCD matches
    result_map = {}
    for row in unique_cccd.values():
        cccd = normalize_cccd(row.get('CCCD'))
        result_map[cccd] = row
        
    for key, row in unique_name_khoa.items():
        # Only add if not already covered by a CCCD match (redundant but safe)
        found = False
        for r in result_map.values():
            if normalize_name(r.get('Họ và tên')) == key[0] and str(r.get('Khoá')).strip() == key[1]:
                found = True
                break
        if not found:
            result_map[f"nk_{key[0]}_{key[1]}"] = row

    deduplicated = list(result_map.values())
    for r in deduplicated: r.pop('_quality', None)
    
    # Reset STT
    deduplicated.sort(key=lambda x: int(x.get('STT', 9999)))
    for i, row in enumerate(deduplicated):
        row['STT'] = i + 1
    return deduplicated

def deduplicate_dat_table(dat_table):
    """Loại bỏ trùng lặp trong bảng DAT - ưu tiên CCCD"""
    if not dat_table: return []
    
    unique_cccd = {}
    unique_name_khoa = {}
    
    from excel_processor import normalize_cccd
    
    for row in dat_table:
        if not isinstance(row, dict): continue
        cccd = normalize_cccd(row.get('CCCD', ''))
        name = normalize_name(row.get('Họ và tên', ''))
        khoa = str(row.get('Mã khoá', '')).strip()
        
        quality = sum(1 for k in ['Tổng km', 'Tổng giờ', 'Đêm', 'Mã học viên', 'CCCD', 'Ngày sinh'] if str(row.get(k, '')).strip() and str(row.get(k, '')).strip().lower() != 'nan')
        
        if cccd:
            if cccd not in unique_cccd or quality > unique_cccd[cccd]['_quality']:
                row['_quality'] = quality
                unique_cccd[cccd] = row
        elif name and khoa:
            key = (name, khoa)
            if key not in unique_name_khoa or quality > unique_name_khoa[key]['_quality']:
                row['_quality'] = quality
                unique_name_khoa[key] = row
                
    result_map = {}
    for row in unique_cccd.values():
        cccd = normalize_cccd(row.get('CCCD'))
        result_map[cccd] = row
        
    for key, row in unique_name_khoa.items():
        found = False
        for r in result_map.values():
            if normalize_name(r.get('Họ và tên')) == key[0] and str(r.get('Mã khoá', '')).strip() == key[1]:
                found = True
                break
        if not found:
            result_map[f"nk_{key[0]}_{key[1]}"] = row

    deduplicated = list(result_map.values())
    for r in deduplicated: r.pop('_quality', None)
    
    deduplicated.sort(key=lambda x: int(x.get('STT', 9999)))
    for i, row in enumerate(deduplicated):
        row['STT'] = i + 1
    return deduplicated

def optimize_sync_with_ai(dat_table, student_table, client=None):
    """Sử dụng OpenAI để tối ưu hóa việc đồng bộ dữ liệu"""
    if not dat_table or not student_table: return dat_table, 0, 0
    updated, matched = 0, 0
    
    # Create lookups
    exact_lookup = {f"{str(s.get('Họ và tên', '')).strip()}_{str(s.get('Khoá', '')).strip()}": s for s in student_table if isinstance(s, dict)}
    norm_lookup = {f"{normalize_name(s.get('Họ và tên', ''))}_{s.get('Khoá', '')}": s for s in student_table if isinstance(s, dict)}
    
    for dat_row in dat_table:
        if not isinstance(dat_row, dict): continue
        name, khoa = str(dat_row.get('Họ và tên', '')).strip(), str(dat_row.get('Mã khoá', '')).strip()
        student = exact_lookup.get(f"{name}_{khoa}") or norm_lookup.get(f"{normalize_name(name)}_{khoa}")
        
        if not student and client:
            for key, cand in norm_lookup.items():
                cand_name, cand_khoa = key.split('_')[0], cand_khoa = cand.get('Khoá', '')
                if cand_khoa == khoa and fuzzy_match_names_with_ai(name, cand_name, client):
                    student = cand
                    break
        
        if student:
            matched += 1
            for k, sk in [('CCCD', 'CCCD'), ('Ngày sinh', 'Ngày sinh'), ('Mã học viên', 'Mã học viên')]:
                val = str(student.get(sk, '')).strip()
                if val and val != 'nan' and (k != 'Mã học viên' or not str(dat_row.get(k, '')).strip()):
                    dat_row[k] = val
                    updated += 1
    return dat_table, updated, matched
def is_dat_row_matched_with_sheet1(dat_row, student_table):
    """Kiểm tra xem 1 dòng DAT có tương ứng với học viên nào trong Sheet 1 không - ưu tiên CCCD"""
    if not student_table or not dat_row: return False
    
    from excel_processor import normalize_cccd
    dat_cccd = normalize_cccd(dat_row.get('CCCD', ''))
    dat_name = normalize_name(dat_row.get('Họ và tên', ''))
    dat_khoa = str(dat_row.get('Mã khoá', '')).strip()
    
    for s in student_table:
        # Match by CCCD (Strongest match)
        s_cccd = normalize_cccd(s.get('CCCD', ''))
        if dat_cccd and s_cccd and dat_cccd == s_cccd:
            return True
            
        # Match by Name + Khoa (Fallback)
        if dat_name and normalize_name(s.get('Họ và tên')) == dat_name:
            if dat_khoa and str(s.get('Khoá')).strip() == dat_khoa:
                return True
    return False

def fetch_dat_for_student_bg(cccd, name, khoa_short="", birth_date="", scraper=None):
    """
    Tra cứu DAT trong background.
    Trả về: (data_dict, error_msg)
    """
    try:
        from dat_utils import DatScraper
        
        # Nếu không truyền scraper từ ngoài vào (chờ tương thích cũ), lấy từ session_state
        if scraper is None:
            if 'dat_scraper' not in st.session_state:
                st.session_state.dat_scraper = DatScraper()
            scraper = st.session_state.dat_scraper

        if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False):
            success, msg = scraper.login()
            if success: 
                st.session_state.dat_logged_in = True
            else:
                return None, f"Lỗi đăng nhập: {msg}"
                
        if not getattr(scraper, 'is_logged_in', False) and not st.session_state.get('dat_logged_in', False): 
            return None, "Chưa đăng nhập vào hệ thống DAT"
        
        from excel_processor import normalize_cccd
        t_cccd = normalize_cccd(cccd)
        
        search_course = "ALL"
        search_course_name = None  # Tên khóa dử liệu gốc (trước khi map sang ID)
        if khoa_short and str(khoa_short).isdigit():
            search_course = str(khoa_short)
            # Lấy tên khóa tương ứng
            search_course_name = scraper.courses.get(search_course)
        elif khoa_short:
            if not scraper.courses:
                scraper.get_courses()
            k_norm = re.sub(r'[^a-z0-9]', '', str(khoa_short).lower())
            for cid, cname in scraper.courses.items():
                cname_norm = re.sub(r'[^a-z0-9]', '', str(cname).lower())
                if k_norm and k_norm in cname_norm:
                    search_course = cid
                    search_course_name = cname  # Lưu lại tên khóa thực sự từ website
                    break
        
        # Chiến lược 1: Tìm theo Tên (Ưu tiên hàng đầu vì CCCD filter đang lỗi trên server)
        if name:
            res, err = scraper.search_student(search_course, name.strip(), search_course_name)
            
            if (not res or len(res) == 0) and search_course != "ALL":
                res, err = scraper.search_student("ALL", name.strip(), search_course_name)
            
            if res:
                # 1a. Khớp chính xác CCCD nếu có và được trả về
                if t_cccd:
                    for r in res:
                        if normalize_cccd(r.get('CCCD')) == t_cccd:
                            return r, None
                
                # 1b. Khớp theo tên + ngày sinh
                norm_target_name = normalize_name(name)
                found_name_but_mismatch = None
                for r in res:
                    if normalize_name(r.get('Họ và tên')) == norm_target_name:
                        # Nếu có ngày sinh, kiểm tra ngày sinh
                        if birth_date and r.get('Ngày sinh'):
                            from excel_processor import normalize_date
                            if normalize_date(r.get('Ngày sinh')) == normalize_date(birth_date):
                                return r, None
                            else:
                                found_name_but_mismatch = r
                        else:
                            # Không có ngày sinh để đối chiếu, lấy kết quả đầu tiên khớp tên
                            return r, None
                            
                if found_name_but_mismatch:
                    # Nếu tìm thấy tên nhưng sai ngày sinh/CCCD, không vội trả về lỗi ngay,
                    # để còn thử tìm theo CCCD ở chiến lược fallback bên dưới.
                    pass
            elif err and "Success" not in err:
                # Log lỗi nhưng tiếp tục sang CCCD
                pass

        # Chiến lược 2: Tìm theo CCCD (Dùng làm fallback)
        if t_cccd:
            # 2a. Thử tìm trong khóa cụ thể nếu có
            res, err = scraper.search_student(search_course, t_cccd, search_course_name)
            
            # 2b. Nếu không thấy, thử tìm "ALL"
            if (not res or len(res) == 0) and search_course != "ALL":
                res, err = scraper.search_student("ALL", t_cccd, search_course_name)
            
            if res:
                # Do CCCD filter đang lỗi trả về cả list, ta phải quét list để tìm đúng người
                for r in res:
                    if normalize_cccd(r.get('CCCD')) == t_cccd:
                        return r, None
            elif err and "Success" not in err:
                return None, f"Lỗi tìm kiếm CCCD: {err}"

        return None, "Không tìm thấy học viên trên hệ thống"
    except Exception as e:
        import traceback
        return None, f"Lỗi fetch_bg: {str(e)}"

def capitalize_words(s):
    if not s or not isinstance(s, str): return s
    return ' '.join(w.capitalize() for w in s.split())

def check_duplicate_student(student_table, name, khoa, dob):
    for i, s in enumerate(student_table):
        if normalize_name(s.get('Họ và tên')) == normalize_name(name) and s.get('Khoá') == khoa:
            if str(s.get('Ngày sinh', '')).strip() == str(dob).strip():
                return 'exact', {'index': i + 1}
            return 'different_dob', {'index': i + 1, 'ngay_sinh': s.get('Ngày sinh')}
    return None, None

def check_khoa_exists(combined_df, khoa_name):
    # 1. Chuẩn hóa để so sánh: chỉ giữ lại chữ và số
    k_raw = normalize_nfc(str(khoa_name))
    k_norm = re.sub(r'[^a-zA-Z0-9]', '', k_raw).lower()
    if not k_norm: return False
    
    # 2. Kiểm tra trong combined_df (Dữ liệu đã upload)
    if combined_df is not None and not combined_df.empty:
        for col in combined_df.columns:
            col_nfc = normalize_nfc(str(col)).lower()
            if any(kw in col_nfc for kw in ['file', 'nguồn', 'khoá', 'khóa']):
                # So sánh sau khi loại bỏ mọi ký tự không phải chữ và số
                col_data_norm = combined_df[col].astype(str).str.replace(r'[^a-zA-Z0-9]', '', regex=True).str.lower()
                if col_data_norm.str.contains(k_norm, regex=False, na=False).any(): 
                    return True
                    
    # 3. Kiểm tra trong danh sách khóa học chính thức (courses.json)
    if os.path.exists('courses.json'):
        try:
            with open('courses.json', 'r', encoding='utf-8') as f:
                official_courses = json.load(f)
                for cid, cname in official_courses.items():
                    # Check name - normalize and compare
                    cname_nfc = normalize_nfc(str(cname))
                    cname_norm = re.sub(r'[^a-zA-Z0-9]', '', cname_nfc).lower()
                    if k_norm in cname_norm:
                        return True
                    # Check ID
                    if k_norm == str(cid).strip().lower():
                        return True
        except: pass
        
    return False

def find_student_info_by_file(combined_df, name, khoa_name):
    if combined_df is None or combined_df.empty: return None
    n = normalize_name(name)
    k_norm = re.sub(r'[^a-zA-Z0-9]', '', str(khoa_name)).lower()
    
    # 1. Prepare search space
    # Find course mask using vectorized normalization
    course_mask = pd.Series(False, index=combined_df.index)
    course_cols = [c for c in combined_df.columns if any(kw in c.lower() for kw in ['file', 'nguồn', 'khoá', 'khóa'])]
    for col in course_cols:
        course_mask |= combined_df[col].astype(str).str.replace(r'[^a-zA-Z0-9]', '', regex=True).str.lower().str.contains(k_norm, regex=False, na=False)
    
    df_search = combined_df[course_mask]
    if df_search.empty: df_search = combined_df # Fallback to all data if course not found
    
    # 2. Find student by name (Vectorized)
    name_cols = [col for col in df_search.columns if any(kw in str(col).lower() for kw in ['họ và tên', 'tên học viên', 'ten hoc vien', 'hovaten', 'tên', 'name', 'họ'])]
    
    for col in name_cols:
        # Vectorized normalize_name logic (basic equivalent for speed)
        # Note: For complex NFC normalization, we might still need a loop, but on a much smaller subset
        matches = df_search[df_search[col].apply(normalize_name) == n]
        if not matches.empty:
            return matches.iloc[0]
            
    # Final fallback: search everything
    for col in df_search.columns:
        if col in name_cols: continue
        matches = df_search[df_search[col].apply(normalize_name) == n]
        if not matches.empty:
            return matches.iloc[0]
            
    return None

def find_all_student_info_by_file(combined_df, name, khoa_name):
    """
    Tìm tất cả học viên khớp tên trong khóa sử dụng vectorization & robust matching.
    """
    if combined_df is None or combined_df.empty: return []
    n = normalize_name(name)
    n_no_accent = remove_accents(n)
    k_norm = re.sub(r'[^a-zA-Z0-9]', '', str(khoa_name)).lower()
    
    # 1. Filter by Course (Vectorized)
    course_mask = pd.Series(False, index=combined_df.index)
    course_cols = [c for c in combined_df.columns if any(kw in normalize_nfc(str(c)).lower() for kw in ['file', 'nguồn', 'khoá', 'khóa'])]
    for col in course_cols:
        course_mask |= combined_df[col].astype(str).str.replace(r'[^a-zA-Z0-9]', '', regex=True).str.lower().str.contains(k_norm, regex=False, na=False)
    
    df_search = combined_df[course_mask]
    if df_search.empty: df_search = combined_df # Fallback
    
    # 2. Find Student Matches - Hai giai đoạn (Exact NFC -> Accent-insensitive)
    name_cols = [col for col in df_search.columns if any(kw in normalize_nfc(str(col)).lower() for kw in ['họ và tên', 'tên học viên', 'ten hoc vien', 'hovaten', 'tên', 'name', 'họ'])]
    all_cols = list(df_search.columns)
    
    results = []
    
    def deduplicate_rows(rows):
        if not rows: return []
        unique_rows = []
        seen = set()
        for r in rows:
            r_dict = {str(k).lower().strip(): str(v).strip() for k, v in r.items() if pd.notna(v) and str(v).strip() and str(v).strip().lower() != 'nan'}
            for key_to_remove in ['nguồn_file', 'sheet', 'stt']:
                r_dict.pop(key_to_remove, None)
            sig = frozenset(r_dict.items())
            if sig not in seen:
                seen.add(sig)
                unique_rows.append(r)
        return unique_rows

    # Stage 1: Exact matches (Normalized NFC, case-insensitive)
    for col in name_cols:
        matches = df_search[df_search[col].apply(normalize_name) == n]
        if not matches.empty:
            results.extend(matches.to_dict('records'))
            
    # Stage 2: Fallback to accent-insensitive match across ALL columns ONLY IF no match found
    if not results:
        for col in all_cols:
            matches = df_search[df_search[col].apply(lambda x: remove_accents(normalize_name(x))) == n_no_accent]
            if not matches.empty:
                results.extend(matches.to_dict('records'))

    return deduplicate_rows(results)

def map_column_names(df):
    """Giữ lại để tương thích ngược, nhưng khuyến khích dùng get_value_from_row"""
    mapping = {}
    cols = [c.lower() for c in df.columns]
    cols_norm = [re.sub(r'[^a-z0-9\s]', '', c).strip() for c in cols]
    
    for i, c in enumerate(cols):
        c_norm = cols_norm[i]
        if any(kw in c for kw in ['tên', 'họ', 'name']) or 'hovaten' in c_norm: 
            if 'họ và tên' not in mapping: mapping['họ và tên'] = df.columns[i]
        if any(kw in c for kw in ['ngày sinh', 'năm sinh', 'dob', 'birth']) or (all(kw in c_norm for kw in ['ngay', 'sinh'])) or ('ngaysinh' in c_norm or 'namsinh' in c_norm):
            if 'ngày sinh' not in mapping: mapping['ngày sinh'] = df.columns[i]
        if any(kw in c for kw in ['cccd', 'cmnd', 'định danh', 'soá cccd', 'soá cmnd']) or 'socccd' in c_norm: 
            if 'cccd' not in mapping: mapping['cccd'] = df.columns[i]
        if any(kw in c for kw in ['địa chỉ', 'quê quán', 'address', 'nơi ở', 'nôi cö truù']) or 'diachi' in c_norm: 
            if 'địa chỉ' not in mapping: mapping['địa chỉ'] = df.columns[i]
        if any(kw in c for kw in ['thầy', 'giáo viên', 'instructor', 'gv', 'giảng viên']) or 'gv' in c_norm: 
            if 'thầy' not in mapping: mapping['thầy'] = df.columns[i]
    return mapping

def get_value_from_row(row, category):
    """Trích xuất giá trị từ một row (Series) dựa trên category (ngay_sinh, cccd, dia_chi, thay)"""
    if row is None or len(row) == 0: return ''
    
    patterns = {
        'ngay_sinh': ['ngày sinh', 'năm sinh', 'dob', 'birth', 'ngaysinh', 'namsinh', 'ngay tháng năm sinh', 'năm sinh', 'n.sinh', 'ns', 'sinh ngày', 'ngaøy sinh'],
        'cccd': ['cccd', 'cmnd', 'định danh', 'socccd', 'số định danh', 'định danh cá nhân', 'số chứng minh nhân dân', 'số căn cước công dân', 'soá cccd', 'soá cmnd'],
        'dia_chi': ['địa chỉ', 'quê quán', 'address', 'nơi ở', 'diachi', 'thường trú', 'hộ khẩu', 'nơi cư trú', 'dia chi', 'trú quán', 'tru quan', 'hộ khẩu thường trú', 'địa chỉ liên lạc', 'dc liên lạc', 'nôi cö truù', 'queù quaùn'],
        'thầy': ['thầy', 'giáo viên', 'instructor', 'gv', 'giảng viên', 'giáo viên dạy', 'tên thầy', 'thay', 'giaùo vieân']
    }
    
    if category not in patterns: return ''
    
    target_kws = patterns[category]
    row_cols = [str(c).lower() for c in row.index]
    row_cols_norm = [re.sub(r'[^a-z0-9\s]', '', c).strip() for c in row_cols]
    
    # 1. Thử khớp theo tên cột (Keyword/Norm)
    for i, col_orig in enumerate(row.index):
        c_lower = row_cols[i]
        c_norm = row_cols_norm[i]
        
        is_match = False
        if any(kw in c_lower for kw in target_kws):
            is_match = True
        elif category == 'ngay_sinh' and all(kw in c_norm for kw in ['ngay', 'sinh']):
            is_match = True
        elif any(kw in c_norm for kw in target_kws):
            is_match = True
            
        if is_match:
            val = row[col_orig]
            if pd.notna(val) and str(val).strip().lower() != 'nan' and str(val).strip() != '':
                return str(val).strip()
    
    # 2. Thử khớp theo vị trí nếu là file "Báo cáo 1" (A=STT, B=Name, C=DOB, D=CCCD/Address, E=Address...)
    filename = str(row.get('Nguồn_File', '')).lower()
    if any(kw in filename for kw in ['báo cáo 1', 'bc 1', 'bc1']):
        valid_cols = [col for col in row.index if col not in ['Nguồn_File', 'Sheet']]
        if len(valid_cols) >= 3:
            # Ưu tiên lấy theo vị trí nếu không tìm thấy theo keyword ở trên
            if category == 'ngay_sinh' and len(valid_cols) > 2: return str(row[valid_cols[2]]).strip() if pd.notna(row[valid_cols[2]]) else ''
            if category == 'cccd' and len(valid_cols) > 3: return str(row[valid_cols[3]]).strip() if pd.notna(row[valid_cols[3]]) else ''
            if category == 'dia_chi':
                # Nếu có 5 cột trở lên, địa chỉ thường ở cột 4 hoặc 5
                if len(valid_cols) >= 5: return str(row[valid_cols[4]]).strip() if pd.notna(row[valid_cols[4]]) else ''
                # Nếu chỉ có 4 cột, địa chỉ có thể ở cột 3 (nếu không có cccd)
                elif len(valid_cols) == 4: return str(row[valid_cols[3]]).strip() if pd.notna(row[valid_cols[3]]) else ''
    
    return ''
