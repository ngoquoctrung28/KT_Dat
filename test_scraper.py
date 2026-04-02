import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dat_utils import DatScraper

scraper = DatScraper()
success, msg = scraper.login()
print(f"Login: {success}, {msg}")
if success:
    res, err = scraper.search_student("ALL", "Nguyễn Hoàng An")
    print("Found entries:", len(res))
    with open("test_results.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
