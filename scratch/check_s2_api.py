import requests
import json

url = "http://116.102.98.199:8088/api"
login_url = f"{url}/Login"
search_url = f"{url}/Trainee/Search"

session = requests.Session()
login_data = {"username": "ttshcantho", "password": "@ttshcantho"}
try:
    resp = session.post(login_url, json=login_data, timeout=10)
    print(f"Login Status: {resp.status_code}")
    token = resp.json().get('token') or resp.json().get('Token')
    if token:
        print("Token found.")
        session.headers.update({"Authorization": f"Bearer {token}"})

        search_payload = {"searchTerm": "", "page": 1, "pageSize": 1}
        resp = session.post(search_url, json=search_payload, timeout=10)
        print(f"Search Status: {resp.status_code}")
        data = resp.json()
        items = data.get('items') or []
        if items:
            item = items[0]
            print("Keys in item:")
            for k in item.keys():
                print(f"  {k}: {item[k]}")
        else:
            print("No items found.")
    else:
        print("No token found.")
except Exception as e:
    print(f"Error: {e}")
