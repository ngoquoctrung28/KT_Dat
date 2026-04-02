import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dat_utils import DatScraper

scraper = DatScraper()
success, msg = scraper.login()
if success:
    res, err = scraper.search_student("ALL", "087205019182")
    with open("test_cccd_out.json", "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)
