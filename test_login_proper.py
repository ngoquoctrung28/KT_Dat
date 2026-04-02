import requests
import json

url = "https://staging-api.lotuslms.com/user/login"

data = {
    "lname": "admin04",
    "pass": "Trung@24",
    "submit": "1",
    "_sand_ajax": "1",
    "_sand_platform": "3",
    "_sand_readmin": "1",
    "_sand_is_wan": "false",
    "_sand_ga_sessionToken": "",
    "_sand_ga_browserToken": "",
    "_sand_domain": "shlxcgdbcantho",
    "_sand_masked": "",
    "_sand_use_internal_network": "0",
    "allow_cache_api_cdn": "1",
    "_sand_user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "Accept": "application/json, text/plain, */*",
    "Origin": "https://shlxcgdbcantho.huelms.com",
    "Referer": "https://shlxcgdbcantho.huelms.com/user/login"
}

session = requests.Session()
resp = session.post(url, data=data, headers=headers)

print(f"Status Code: {resp.status_code}")
print("Response text:")
print(resp.text[:1000])
print("\nSession Cookies:")
print(session.cookies.get_dict())
