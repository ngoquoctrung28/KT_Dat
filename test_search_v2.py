import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging to see details
logging.basicConfig(level=logging.INFO)

def test_search():
    scraper = DatScraper()
    print("Attempting login...")
    success, msg = scraper.login()
    print(f"Login outcome: {success}, {msg}")
    
    if success:
        print("Fetching search page...")
        search_page_resp = scraper.session.get(scraper.SEARCH_PAGE_URL)
        with open("search_page.html", "w", encoding="utf-8") as f:
            f.write(search_page_resp.text)
        print("Search page HTML saved to search_page.html")

        print("Fetching courses...")
        courses = scraper.get_courses()
        print(f"Found {len(courses)} courses.")
        
        # Test search with a known CCCD
        query = '92206004072'
        print(f"Searching for CCCD: {query} in ALL courses...")
        # Use a more direct approach to get raw response
        search_data = {
            'submitGetHV': 'ALL',
            'DsKhoaHoc': 'ALL',
            'MaDK': query,
            'ListKhoaHoc': '[object Object]'
        }
        resp = scraper.session.post(scraper.API_URL, data=search_data)
        with open("search_debug.html", "w", encoding="utf-8") as f:
            f.write(resp.text)
        print("Raw search HTML saved to search_debug.html")
        
        results = scraper.parse_student_results(resp.text)
        if results:
            print(f"Found {len(results)} results.")
            for i, r in enumerate(results):
                try:
                    # Avoid console encoding issues by printing keys or safe values
                    print(f"Result {i+1}: CCCD={r.get('CCCD')}, Name={r.get('Họ và tên')[:5]}..., Khoa={r.get('Mã khoá')}")
                except:
                    print(f"Result {i+1}: (Encountered print error, but result exists)")
        else:
            print("No results found.")
    else:
        print("Cannot proceed with search without login.")

if __name__ == "__main__":
    test_search()
