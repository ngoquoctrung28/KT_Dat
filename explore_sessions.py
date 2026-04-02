import sys
import logging
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Configure logging
logging.basicConfig(level=logging.INFO)

def explore_sessions():
    scraper = DatScraper()
    success, msg = scraper.login()
    if not success:
        return
    
    url = f"{scraper.BASE_URL}/xemphien.php"
    print(f"Accessing {url}...")
    resp = scraper.session.get(url)
    with open("sessions.html", "w", encoding="utf-8") as f:
        f.write(resp.text)
    print("Sessions page HTML saved to sessions.html")

if __name__ == "__main__":
    explore_sessions()
