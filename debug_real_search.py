
import logging
import sys
import os

# Configure logging to see what's happening
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Add current directory to path
sys.path.append(os.getcwd())

from dat_utils import DatScraper

def test_search():
    scraper = DatScraper("92005", "@92005@")
    print("--- Testing Login ---")
    success, msg = scraper.login()
    print(f"Login Result: {success}, {msg}")
    
    if success:
        print("\n--- Fetching Courses ---")
        courses = scraper.get_courses()
        print(f"Found {len(courses)} courses.")
        
        # Test queries
        test_queries = ["92206004072", "HUYNH VAN HAU"] 
        
        for query in test_queries:
            # Use ASCII safe printing for the console
            print(f"\n--- Testing Search for: '{query}' ---")
            results, msg = scraper.search_student("ALL", query)
            print(f"Search Result Status: {msg}")
            
            if results:
                print(f"Found {len(results)} students.")
                for i, s in enumerate(results[:2]):
                    name = s.get('Họ và tên', 'N/A')
                    cccd = s.get('CCCD', 'N/A')
                    course = s.get('Mã khoá', 'N/A')
                    # Print safely
                    try:
                        print(f"Student {i+1}: {name} - {cccd} - Course: {course}")
                    except:
                        print(f"Student {i+1}: (Contains Unicode) - {cccd} - Course: (Unicode)")
            else:
                print("No results found.")
                # Always show some HTML snippet for debug if no results
                if os.path.exists('debug_html.txt'):
                    with open('debug_html.txt', 'r', encoding='utf-8') as f:
                        html = f.read()
                        print(f"HTML Length: {len(html)}")
                        print("HTML Snippet (first 1000 chars):")
                        # Print first 1000 chars, removing non-ascii for console
                        clean_html = "".join([c if ord(c) < 128 else '?' for c in html[:1000]])
                        print(clean_html)

if __name__ == "__main__":
    test_search()
