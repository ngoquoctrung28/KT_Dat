import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Finding occurrences of _sand_session_id...")

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "_sand_session_id" in url:
            print(f"URL: {url}")
            break
            
    if entry.get("method") == "Network.responseReceived":
        resp = entry.get("params", {}).get("response", {})
        url = resp.get("url", "")
        headers = resp.get("headers", {})
        if "set-cookie" in str(headers).lower() and "_sand_session_id" in str(headers).lower():
            print(f"Set-Cookie in Response: {url}")
            print(f"Headers: {headers}")
