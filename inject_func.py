import re

with open('app.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Tạo hàm mới fetch_dat_for_student_bg
new_func = '''
def fetch_dat_for_student_bg(cccd, name):
    """Tự động lấy dữ liệu DAT cho 1 học viên"""
    try:
        if 'dat_scraper' not in st.session_state:
            from dat_utils import DatScraper
            st.session_state.dat_scraper = DatScraper()
            st.session_state.dat_logged_in = False
            
        scraper = st.session_state.dat_scraper
        if not st.session_state.dat_logged_in:
            success, _ = scraper.login()
            if success:
                st.session_state.dat_logged_in = True
                
        if st.session_state.dat_logged_in and cccd:
            results, _ = scraper.search_student("ALL", cccd, "Tất cả khóa học")
            if results and len(results) > 0:
                # Tìm kết quả khớp CCCD
                matched = next((r for r in results if str(r.get('CCCD', '')).strip() == cccd), results[0])
                return {
                    'Tổng km': str(matched.get('Tổng km', '')).strip(),
                    'Tổng giờ': str(matched.get('Tổng giờ', '')).strip(),
                    'Đêm': str(matched.get('Đêm', '')).strip(),
                    'Khóa': str(matched.get('Khóa', '')).strip()
                }
    except Exception as e:
        pass
    return None

'''

if 'def fetch_dat_for_student_bg' not in text:
    text = text.replace('def check_trang_thai_dat(', new_func + 'def check_trang_thai_dat(')

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(text)
print('Done adding function')
