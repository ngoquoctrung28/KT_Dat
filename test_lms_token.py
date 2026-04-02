import requests
import json

token = "9488a_S3F8R"
school = "shlxcgdbcantho"

headers_to_try = [
    {
        "Token": token,
        "School": school,
    },
    {
        "Authorization": f"Bearer {token}",
        "School": school,
    },
    {
        "token": token,
        "school": school,
    }
]

apis = [
    f"https://{school}.huelms.com/api/user/info",
    "https://api.lotuslms.com/user/info",
    "https://staging-api.lotuslms.com/user/info",
    f"https://{school}.huelms.com/user/info"
]

for api in apis:
    for headers in headers_to_try:
        try:
            print(f"Testing {api} with headers {headers}")
            response = requests.get(api, headers=headers, timeout=5)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print(response.text[:200])
        except Exception as e:
            pass
