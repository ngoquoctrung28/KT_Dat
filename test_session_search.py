import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_session_search():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    query_cccd = '087187012462'
    url = f"{scraper.BASE_URL}/xemphien.php"
    print(f"Searching for CCCD: {query_cccd} on {url}...")
    
    payload = {
        'MaDK': query_cccd,
        'submitGetHV': 'ALL' # It uses the value from the button
    }
    
    resp = scraper.session.post(url, data=payload)
    with open("session_search_result.html", "w", encoding="utf-8") as f:
        f.write(resp.text)
    
    if query_cccd in resp.text:
         print("SUCCESS: CCCD found in session search response!")
         # Check if it isolated the result
         if 'LÊ THỊ TỐ TRANG' in resp.text and 'NGÔ NGỌC THẮNG' not in resp.text:
             print("SUCCESS: Sessions search is correctly filtered!")
         else:
             print("PARTIAL: CCCD found but might be unfiltered.")
    else:
        print("FAILURE: CCCD NOT found in session search response.")

if __name__ == "__main__":
    test_session_search()
