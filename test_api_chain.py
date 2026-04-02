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

resp_data = resp.json()
print("Keys in response:", resp_data.keys())

# The session ID might be in result as token?
result = resp_data.get("result", {})
print("Token in result:", result.get("token"))
print("Session ID in result:", result.get("session_id"))

# Test if we can call API with returned token or with cookies?
token = result.get("token")

# Let's try calling another API
info_url = "https://staging-api.lotuslms.com/api/v2/user/info"
info_data = {
    "submit": "1",
    "_sand_ajax": "1",
    "_sand_platform": "3",
    "_sand_readmin": "1",
    "_sand_is_wan": "false",
    "_sand_domain": "shlxcgdbcantho",
    "_sand_token": token,
    "_sand_use_internal_network": "0",
    "allow_cache_api_cdn": "1"
}

resp2 = session.post(info_url, data=info_data, headers=headers)
print("\nCall /api/v2/user/info Status:", resp2.status_code)
try:
    print(resp2.json().get('success'))
except:
    pass

