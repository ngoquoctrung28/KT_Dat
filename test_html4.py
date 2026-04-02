import json
import re
from dat_utils import DatScraper

scraper = DatScraper()
if scraper.login()[0]:
    # 1. Get tim-kiem-hv-ct.php to extract ListKhoaHoc
    response = scraper.session.get("http://dat.taydo.store:55/tim-kiem-hv-ct.php")
    
    # regex to find const ListKhoaHoc = { ... };
    match = re.search(r'const ListKhoaHoc = (\{.*?\});', response.text)
    list_khoa_hoc = {}
    if match:
        json_str = match.group(1)
        pairs = re.findall(r'(\d+):\s*"([^"]+)"', json_str)
        list_khoa_hoc = {k: v for k, v in pairs}
    
    payload = [
        ("submitGetHV", "ALL"),
        ("DsKhoaHoc", "ALL"),
        ("MaDK", ""),
    ]
    for i, (k, v) in enumerate(list_khoa_hoc.items()):
        if i >= 5: break
        payload.append((f"ListKhoaHoc[{k}]", v))

        
    print(f"Payload has {len(payload)} items")
    
    res = scraper.session.post(
        "http://dat.taydo.store:55/getHvSoNhieu.php",
        data=payload
    )
    with open("raw_html4.html", "w", encoding="utf-8") as f:
        f.write(res.text)
    print("Done")
else:
    print("Login failed")
