import requests
import uuid
import json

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
    
    resp = session.post(url, data=data, headers=headers)
    return resp.json()

# Main
login_res = login()
token = login_res["result"]["token"]
uiid = login_res["result"]["iid"]

print("1. Listing courses...")
courses_res = call_api("/course/api/get-courses")
if courses_res.get("success"):
    courses = courses_res.get("result", [])
    print(f"Found {len(courses)} courses.")
    for c in courses[:10]:
        print(f"ID: {c.get('id')} | Name: {c.get('name')}")
else:
    print("Failed to get courses", courses_res)

print("\n2. Trying to search for enrolment plans (Kế hoạch tuyển sinh)...")
plans_res = call_api("/enrolment-plan/api/get-list")
if plans_res.get("success"):
    plans = plans_res.get("result", [])
    print(f"Found {len(plans)} enrolment plans.")
    for p in plans[:10]:
        print(f"ID: {p.get('id')} | Name: {p.get('name')}")
else:
    # try another path
    print("Trying /enrolment-plan/api/search...")
    plans_res = call_api("/enrolment-plan/api/search")
    if plans_res.get("success"):
        plans = plans_res.get("result", {}).get("list", [])
        print(f"Found {len(plans)} plans via search.")
        for p in plans[:10]:
            print(f"ID: {p.get('id')} | Name: {p.get('name')}")
