import requests
import json
import uuid

url = "https://staging-api.lotuslms.com/user/login"
school = "shlxcgdbcantho"
session_id = str(uuid.uuid4())

data = {
    "lname": "admin04",
    "pass": "Trung@24",
    "submit": "1",
    "_sand_ajax": "1",
    "_sand_platform": "3",
    "_sand_readmin": "1",
    "_sand_is_wan": "false",
    "_sand_domain": school,
    "_sand_session_id": session_id,
    "allow_cache_api_cdn": "1",
    "_sand_user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": f"https://{school}.huelms.com",
    "Referer": f"https://{school}.huelms.com/user/login"
}

session = requests.Session()
resp = session.post(url, data=data, headers=headers)

print(f"Status: {resp.status_code}")
print("\n--- Response Headers ---")
for k, v in resp.headers.items():
    print(f"{k}: {v}")

print("\n--- Response JSON (short) ---")
try:
    res_json = resp.json()
    print(json.dumps(res_json, indent=2, ensure_ascii=False)[:500])
except:
    print(resp.text[:500])

print("\n--- Cookies ---")
print(session.cookies.get_dict())
