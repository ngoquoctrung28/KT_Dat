import requests
import json
import uuid

# Generate a random UUID for our session
my_session_id = str(uuid.uuid4())
school = "shlxcgdbcantho"

login_url = "https://staging-api.lotuslms.com/user/login"
login_data = {
    "lname": "admin04",
    "pass": "Trung@24",
    "submit": "1",
    "_sand_ajax": "1",
    "_sand_platform": "3",
    "_sand_readmin": "1",
    "_sand_is_wan": "false",
    "_sand_domain": school,
    "_sand_session_id": my_session_id,
    "_sand_use_internal_network": "0",
    "allow_cache_api_cdn": "1",
    "_sand_user_agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36"
}

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/145.0.0.0 Safari/537.36",
    "Origin": f"https://{school}.huelms.com",
    "Referer": f"https://{school}.huelms.com/user/login",
    "Accept": "application/json, text/plain, */*"
}

session = requests.Session()
print("1. Logging in...")
resp = session.post(login_url, data=login_data, headers=headers)
print(f"Login Status: {resp.status_code}")
resp_data = resp.json()

if not resp_data.get("success"):
    print("Login failed!", resp.text)
    exit(1)
    
token = resp_data.get("result", {}).get("token")
print(f"Login successful! Got token: {token}")

print("\n2. Calling /api/v2/user/info...")
info_url = f"https://staging-api.lotuslms.com/api/v2/user/info?submit=1&_sand_ajax=1&_sand_platform=3&_sand_readmin=1&_sand_is_wan=false&_sand_domain={school}&_sand_session_id={my_session_id}&_sand_use_internal_network=0&allow_cache_api_cdn=1&_sand_user_agent=Mozilla/5.0"
info_data = {
    "submit": "1",
    "_sand_ajax": "1",
    "_sand_platform": "3",
    "_sand_readmin": "1",
    "_sand_is_wan": "false",
    "_sand_domain": school,
    "_sand_token": token,
    "_sand_session_id": my_session_id,
    "_sand_use_internal_network": "0",
    "allow_cache_api_cdn": "1",
    "_sand_uiid": str(resp_data.get("result", {}).get("iid")),
    "_sand_device_uuid": "267a245b-bc69-4266-8405-b9ef2809e0c0",
    "_sand_web_url": f"https://{school}.huelms.com/teacher",
}

resp2 = session.post(info_url, data=info_data, headers=headers)
print(f"Info Status: {resp2.status_code}")
print("Info Response:", resp2.text[:500])

print("\n3. Calling /teacher to get UI or reports...")
teacher_url = f"https://staging-api.lotuslms.com/conf/api/get-list-of-reports-enable?keys%5B%5D=list_of_reports_enable&multiple=1&load_default=1&submit=1&_sand_ajax=1&_sand_platform=3&_sand_readmin=1&_sand_is_wan=false&_sand_domain={school}&_sand_session_id={my_session_id}&_sand_use_internal_network=0&allow_cache_api_cdn=1"
teacher_data = {
    "_sand_web_url": f"https://{school}.huelms.com/teacher",
    "_sand_token": token,
    "_sand_session_id": my_session_id,
    "_sand_domain": school,
    "_sand_uiid": str(resp_data.get("result", {}).get("iid")),
    "_sand_device_uuid": "267a245b-bc69-4266-8405-b9ef2809e0c0",
}
resp3 = session.post(teacher_url, data=teacher_data, headers=headers)
print(f"Teacher Conf Status: {resp3.status_code}")
print("Teacher Conf Response:", resp3.text[:300])
