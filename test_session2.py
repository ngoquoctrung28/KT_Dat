import asyncio
from dat_utils import DatScraper

scraper = DatScraper()
success, msg = scraper.login()
print(f"Login success: {success}, msg: {msg}")

url = f"{scraper.BASE_URL}/view/LoadPhienSQL.php"
data = {"IDHV": "21574|92005-20251125-150247|0"}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Referer": f"{scraper.BASE_URL}/tim-kiem-hv-ct.php",
    "X-Requested-With": "XMLHttpRequest",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8"
}

try:
    print("Fetching sessions...")
    response = scraper.session.post(url, data=data, headers=headers, timeout=10)
    print(f"Status: {response.status_code}")

    with open("test_session_dat_out.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Saved to test_session_dat_out.html")
except Exception as e:
    print("Error:", e)
