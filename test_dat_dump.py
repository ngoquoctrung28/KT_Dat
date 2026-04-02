import json
from dat_utils import DatScraper

scraper = DatScraper()
if scraper.login()[0]:
    results, msg = scraper.search_student("ALL", "092206005131")
    with open("test_output.json", "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print("Done")
else:
    print("Login failed")
