from dat_utils import DatScraper
import logging

# Enable logging to see the debug messages
logging.basicConfig(level=logging.INFO)

scraper = DatScraper()
success, msg = scraper.login()
if success:
    print("Login successful.")
    # Fetch and print courses
    courses = scraper.get_courses()
    print(f"Courses fetched: {len(courses)}")
    for cid, cname in courses.items():
        print(f" ID: {cid} -> {cname}")
    
    # Search for a sample student (the one from debug_html previously)
    results, msg = scraper.search_student("ALL", "212517000570")
    if results:
        for s in results:
            print(f"Họ tên: {s.get('Họ và tên')}, Khóa: {s.get('Mã khoá')}")
    else:
        print(f"No results or Error: {msg}")
else:
    print(f"Login failed: {msg}")
