import sys
import logging
sys.path.insert(0, '.')
from ai_utils import fetch_dat_for_student_bg
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_full_strategy():
    scraper = DatScraper()
    # Student data from previous working results
    cccd = '087187012462'
    name = 'LÊ THỊ TỐ TRANG'
    birth_date = '24/03/1987'
    khoa_short = 'ALL'
    
    # This should now trigger the NAME search first
    res, err = fetch_dat_for_student_bg(cccd, name, khoa_short, birth_date, scraper=scraper)
    
    if res:
        print("SUCCESS: Student found using the new strategy!")
        # Use ascii representation to avoid terminal print errors
        print(f"ID: {res.get('Mã học viên')}")
        print(f"KM: {res.get('Tổng km')}, H: {res.get('Tổng giờ')}, N: {res.get('Đêm')}")
    else:
        print(f"FAILURE: {err}")

if __name__ == "__main__":
    test_full_strategy()
