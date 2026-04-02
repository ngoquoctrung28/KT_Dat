import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "login" in url and req.get("method") == "POST":
            print(f"URL: {url}")
            print(f"Payload: {req.get('postData', '')[:1000]}")
            
