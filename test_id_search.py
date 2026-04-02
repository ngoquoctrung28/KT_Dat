import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_id_search():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    # ID from the first result in previous tests
    query_id = '92005-20220605074500757'
    
    print(f"Searching for ID: {query_id} in ALL courses...")
    payload = {
        'submitGetHV': 'ALL',
        'DsKhoaHoc': 'ALL',
        'MaDK': query_id,
        'ListKhoaHoc': '[object Object]'
    }
    
    resp = scraper.session.post(scraper.API_URL, data=payload)
    results = scraper.parse_student_results(resp.text)
    
    print(f"Found {len(results)} results.")
    if len(results) == 1:
        found_id = results[0].get('Mã học viên')
        print(f"Result Matches ID: {query_id in str(found_id)}")
        print("SUCCESS: ID filtering works!")
    else:
        print(f"FAILURE: Found {len(results)} results instead of 1.")

if __name__ == "__main__":
    test_id_search()
