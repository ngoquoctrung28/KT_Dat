import sys
import logging
import json
import re
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_correct_payload():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    # Fetch search page to get ListKhoaHoc
    resp = scraper.session.get(scraper.SEARCH_PAGE_URL)
    match = re.search(r'const ListKhoaHoc = (\{.*?\});', resp.text)
    if not match:
        print("Could not find ListKhoaHoc in page")
        return
    
    list_khoa_hoc = json.loads(match.group(1))
    print(f"Extracted {len(list_khoa_hoc)} courses for ListKhoaHoc.")
    
    # CCCD known to exist but failed before
    query_cccd = '087187012462'
    
    # Try different payload styles for ListKhoaHoc
    # 1. Serialized as ListKhoaHoc[id]=value
    payload = {
        'submitGetHV': 'ALL',
        'DsKhoaHoc': 'ALL',
        'MaDK': query_cccd
    }
    # Add ListKhoaHoc items
    for k, v in list_khoa_hoc.items():
        payload[f'ListKhoaHoc[{k}]'] = v
        
    print(f"Searching for CCCD: {query_cccd} with full ListKhoaHoc payload...")
    resp = scraper.session.post(scraper.API_URL, data=payload)
    results = scraper.parse_student_results(resp.text)
    
    print(f"Found {len(results)} results.")
    if len(results) == 1 and results[0].get('CCCD') == query_cccd:
        print("SUCCESS: CCCD filtering works with full ListKhoaHoc payload!")
    elif len(results) == 20:
        print("FAILURE: Still getting unfiltered results.")
    else:
        print(f"Found {len(results)} results. Check content.")

if __name__ == "__main__":
    test_correct_payload()
