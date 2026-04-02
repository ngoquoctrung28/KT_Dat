import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def explore_dbhv():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    url = f"{scraper.BASE_URL}/DBHV.php"
    print(f"Accessing {url}...")
    resp = scraper.session.get(url)
    with open("dbhv.html", "w", encoding="utf-8") as f:
        f.write(resp.text)
    print("DBHV page HTML saved to dbhv.html")

if __name__ == "__main__":
    explore_dbhv()
