import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_name_search():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    # Name from the first result in previous tests
    query_name = 'LÊ THỊ TỐ TRANG'
    
    payload = {
        'submitGetHV': 'ALL',
        'DsKhoaHoc': 'ALL',
        'MaDK': query_name,
        'ListKhoaHoc': '[object Object]'
    }
    
    resp = scraper.session.post(scraper.API_URL, data=payload)
    results = scraper.parse_student_results(resp.text)
    
    print(f"Found {len(results)} results.")
    if len(results) > 0:
        found_names = [r.get('Họ và tên') for r in results]
        # Check if query_name is in all found names (case insensitive roughly)
        matches = [name for name in found_names if name and query_name.upper() in name.upper()]
        print(f"Number of matches: {len(matches)}")
        
        if len(results) < 20 and len(matches) == len(results):
            print("SUCCESS: Name filtering works and isolated matches!")
        elif len(matches) > 0:
            print("PARTIAL: Name matches found, but list may be unfiltered.")
        else:
            print("FAILURE: No matches in results.")
    else:
        print("No results found.")

if __name__ == "__main__":
    test_name_search()
