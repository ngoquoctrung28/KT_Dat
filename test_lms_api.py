import requests
import json
import sys

sys.stdout.reconfigure(encoding='utf-8')

session = requests.Session()

login_url = "https://staging-api.lotuslms.com/api/v2/user/login"
params = {
    "_sand_domain": "shlxcgdbcantho",
    "_sand_platform": "3",
    "_sand_readmin": "1"
}

payload = {
    "login": "admin04",
    "password": "Trung@24"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Content-Type": "application/json",
    "Accept": "application/json"
}

print("Đang thử POST đăng nhập API...")
resp = session.post(login_url, params=params, json=payload, headers=headers)

print(f"Status Code: {resp.status_code}")
try:
    data = resp.json()
    print("Response JSON:")
    print(json.dumps(data, indent=2, ensure_ascii=False))
except Exception as e:
    print("Response Text:")
    print(resp.text[:1000])

# Try alternative payload if it fails
if resp.status_code != 200 or not resp.json().get('success'):
    print("\nThử payload khác: username/password thay vì login/password")
    payload2 = {
        "username": "admin04",
        "password": "Trung@24"
    }
    resp2 = session.post(login_url, params=params, json=payload2, headers=headers)
    print(f"Status Code 2: {resp2.status_code}")
    try:
        print(json.dumps(resp2.json(), indent=2, ensure_ascii=False))
    except:
        print(resp2.text[:1000])
