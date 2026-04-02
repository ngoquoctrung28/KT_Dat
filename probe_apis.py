import requests
import uuid

# Configuration
school = "shlxcgdbcantho"
username = "admin04"
password = "Trung@24"
session_id = str(uuid.uuid4())
device_uuid = "267a245b-bc69-4266-8405-b9ef2809e0c0"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Origin": f"https://{school}.huelms.com",
    "Referer": f"https://{school}.huelms.com/user/login",
    "Accept": "application/json, text/plain, */*"
}

session = requests.Session()

def login():
    url = "https://staging-api.lotuslms.com/user/login"
    data = {
        "lname": username,
        "pass": password,
        "submit": "1",
        "_sand_ajax": "1",
        "_sand_platform": "3",
        "_sand_readmin": "1",
        "_sand_is_wan": "false",
        "_sand_domain": school,
        "_sand_session_id": session_id,
        "allow_cache_api_cdn": "1",
        "_sand_user_agent": headers["User-Agent"]
    }
    resp = session.post(url, data=data, headers=headers)
    return resp.json()

def call_api(path, extra_params=None):
    url = f"https://staging-api.lotuslms.com{path}"
    data = {
        "submit": "1",
        "_sand_ajax": "1",
        "_sand_platform": "3",
        "_sand_readmin": "1",
        "_sand_is_wan": "false",
        "_sand_domain": school,
        "_sand_session_id": session_id,
        "_sand_token": token,
        "_sand_device_uuid": device_uuid,
        "_sand_uiid": str(uiid),
    }
    if extra_params:
        data.update(extra_params)
    
    # Also add some query params that seem standard
    query_params = {
        "submit": "1",
        "_sand_ajax": "1",
        "_sand_platform": "3",
        "_sand_domain": school,
        "_sand_session_id": session_id
    }
    
    resp = session.post(url, data=data, params=query_params, headers=headers)
    return resp.json()

# Main
login_res = login()
if not login_res.get("success"):
    print("Login failed")
    exit()

token = login_res["result"]["token"]
uiid = login_res["result"]["iid"]
print(f"Logged in as {username}, UIID: {uiid}, Token: {token}")

endpoints = [
    "/student/api/get-student-enrolment-plans",
    "/student/api/get-student-courses-in-enrolment-plans",
    "/report/api/report-learning-course",
    "/user/api/get-student-overview-stats"
]

for ep in endpoints:
    print(f"\n--- Testing Endpoint: {ep} ---")
    try:
        res = call_api(ep)
        print(f"Success: {res.get('success')}")
        if res.get("success"):
            print(str(res.get("result", {}))[:1000])
        else:
            print(f"Message: {res.get('message')}")
    except Exception as e:
        print(f"Error: {e}")
