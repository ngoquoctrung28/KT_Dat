import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def test_search_filtering():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        print("Login failed")
        return
    
    # CCCD known to exist in default results of previous run
    know_cccd = '087187012462'
    
    payloads = [
        {
            'label': 'Old payload (MaDK)',
            'data': {
                'submitGetHV': 'ALL',
                'DsKhoaHoc': 'ALL',
                'MaDK': know_cccd,
                'ListKhoaHoc': '[object Object]'
            }
        },
        {
            'label': 'No ListKhoaHoc',
            'data': {
                'submitGetHV': 'ALL',
                'DsKhoaHoc': 'ALL',
                'MaDK': know_cccd
            }
        },
        {
            'label': 'New key (MaHocVien)',
            'data': {
                'submitGetHV': 'ALL',
                'DsKhoaHoc': 'ALL',
                'MaHocVien': know_cccd
            }
        },
        {
            'label': 'Both keys',
            'data': {
                'submitGetHV': 'ALL',
                'DsKhoaHoc': 'ALL',
                'MaDK': know_cccd,
                'MaHocVien': know_cccd
            }
        }
    ]
    
    for p in payloads:
        print(f"\nTesting: {p['label']}")
        resp = scraper.session.post(scraper.API_URL, data=p['data'])
        results = scraper.parse_student_results(resp.text)
        print(f"Found {len(results)} results.")
        if len(results) > 0:
            first_cccd = results[0].get('CCCD')
            print(f"First result CCCD: {first_cccd}")
            if len(results) == 1 and first_cccd == know_cccd:
                print("SUCCESS: Filtering works!")
            elif first_cccd == know_cccd:
                print("PARTIAL: First result matches, but multiple results returned.")
            else:
                print("FAILURE: Unfiltered or wrong results.")

if __name__ == "__main__":
    test_search_filtering()
