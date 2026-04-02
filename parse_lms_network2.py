import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "api.lotuslms.com" in url or "huelms.com/api" in url:
            print(f"--- API CALL ---")
            print(f"URL: {url}")
            print("Headers:")
            for k, v in req.get("headers", {}).items():
                print(f"  {k}: {v}")
            # print first one only
            break
            
print("\n--- Let's look at requestWillBeSentExtraInfo for staging-api ---")
for entry in data:
    if entry.get("method") == "Network.requestWillBeSentExtraInfo":
        headers = entry.get("params", {}).get("headers", {})
        auth_found = False
        for k in headers:
            if "auth" in k.lower() or "token" in k.lower():
                auth_found = True
        if auth_found or ":path" in headers and "api" in headers[":path"]:
            print("ExtraInfo Headers:")
            for k, v in headers.items():
                print(f"  {k}: {v}")
            break
