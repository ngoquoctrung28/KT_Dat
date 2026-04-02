import sys
import os
import json
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from dat_utils import DatScraper

scraper = DatScraper()
success, msg = scraper.login()
if success:
    courses = scraper.get_courses()
    with open("courses.json", "w", encoding="utf-8") as f:
        json.dump(courses, f, ensure_ascii=False, indent=2)
