import requests

token = "9488a_S3F8R"
school = "shlxcgdbcantho"
device_uuid = "267a245b-bc69-4266-8405-b9ef2809e0c0"

params = {
    "_sand_domain": school,
    "_sand_platform": "3",
    "_sand_readmin": "1"
}

headers_to_try = [
    {"Authorization": f"Bearer {token}"},
    {"Authorization": token},
    {"X-Auth-Token": token},
    {"X-Token": token},
    {"Token": token},
    {"Auth-Token": token},
    {"access_token": token},
    {"x-access-token": token},
    {"jwt": token},
    {"api-key": token},
    {"x-api-key": token},
    {"X-User-Token": token},
    {"User-Token": token},
    # combinations with device
    {"Token": token, "Device-Uuid": device_uuid},
    {"Authorization": f"Bearer {token}", "Device-Uuid": device_uuid},
]

url = "https://api.lotuslms.com/user/info"
url2 = f"https://{school}.huelms.com/api/user/info"
url3 = "https://staging-api.lotuslms.com/api/v2/user/info"

session = requests.Session()
def test(api):
    for headers in headers_to_try:
        try:
            resp = session.get(api, headers=headers, params=params, timeout=5)
            if resp.status_code == 200 and "required_login" not in resp.text:
                print(f"SUCCESS with {api} and headers {headers}")
                print(resp.text[:300])
        except Exception:
            pass

print("Testing...")
test(url)
test(url2)
test(url3)
print("Finished testing")
