import requests
import json

token = "9488a_S3F8R"
school = "shlxcgdbcantho"

params = {
    "_sand_domain": school,
    "_sand_platform": "3",
    "_sand_readmin": "1"
}

headers_to_try = [
    {
        "Token": token,
    },
    {
        "Authorization": f"Bearer {token}",
    },
    {
        "token": token,
    },
    {
        "X-Token": token
    }
]

apis = [
    "https://staging-api.lotuslms.com/api/v2/user/info",
    "https://api.lotuslms.com/api/v2/user/info"
]

session = requests.Session()

for api in apis:
    for headers in headers_to_try:
        try:
            print(f"Testing {api} with headers {headers}")
            response = session.get(api, headers=headers, params=params, timeout=5)
            print(f"Status: {response.status_code}")
            if response.status_code == 200:
                print(response.text[:300])
        except Exception as e:
            pass

# Also try adding token to params
params["_sand_token"] = token
for api in apis:
    try:
        print(f"Testing {api} with token in params")
        response = session.get(api, params=params, timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            print(response.text[:300])
    except Exception as e:
        pass
