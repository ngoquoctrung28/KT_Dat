import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_dbhv_search():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    # Use the CCCD from previous results
    query_cccd = '087187012462'
    
    url = f"{scraper.BASE_URL}/DBHV.php"
    print(f"Searching for CCCD: {query_cccd} on {url}...")
    
    payload = {
        'MaHocVien': query_cccd,
        'submitGetHV': ''
    }
    
    resp = scraper.session.post(url, data=payload)
    with open("dbhv_result.html", "w", encoding="utf-8") as f:
        f.write(resp.text)
    
    if query_cccd in resp.text:
        print("SUCCESS: CCCD found in response!")
        # Check if other students are also there (which would indicate unfiltered)
        if 'NGÔ NGỌC THẮNG' in resp.text: # Second student from unfiltered list
             print("FAILURE: Still unfiltered.")
        else:
             print("SUCCESS: Filtering seems to work on DBHV.php!")
    else:
        print("FAILURE: CCCD NOT found in response.")

if __name__ == "__main__":
    test_dbhv_search()
