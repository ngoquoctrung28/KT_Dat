import requests
import uuid
import json
import sys

# Windows encoding fix
if sys.platform == "win32":
    import codecs
    sys.stdout = codecs.getwriter("utf-8")(sys.stdout.detach())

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
        "allow_cache_api_cdn": "1",
        "_sand_token": token,
        "_sand_device_uuid": device_uuid,
        "_sand_uiid": str(uiid),
    }
    if extra_params:
        data.update(extra_params)
    
    resp = session.post(url, data=data, headers=headers)
    try:
        return resp.json()
    except:
        return {"success": False, "text": resp.text[:200]}

# Main
login_res = login()
token = login_res["result"]["token"]
uiid = login_res["result"]["iid"]

print(f"Logged in, UIID: {uiid}")

# Attempt to get data for hv30 report
# Common LotusLMS report paths
paths = [
    "/report/api/get-data",
    "/report/api/result",
    "/report/api/hv30",
    "/report/api/export-excel",
    "/enrolment-plan-result/api/get-list"
]

for path in paths:
    print(f"\n--- Testing Path: {path} ---")
    res = call_api(path, {"report_code": "hv30", "report_id": "hv30", "code": "hv30"})
    if res.get("success"):
        print("SUCCESS!")
        print(json.dumps(res.get("result"), indent=2, ensure_ascii=False)[:2000])
    else:
        print(f"Failed: {res.get('message') or res.get('text')}")

