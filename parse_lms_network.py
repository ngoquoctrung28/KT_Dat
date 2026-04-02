import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print(f"Total entries: {len(data)}")

auth_headers = set()
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "api" in url.lower() or "shlxc" in url.lower():
            headers = req.get("headers", {})
            for k, v in headers.items():
                if "token" in k.lower() or "auth" in k.lower() or "session" in k.lower() or "cookie" in k.lower():
                    auth_headers.add(f"{k}: {v}")
                    
    if "params" in entry and "headers" in entry["params"]:
        headers = entry["params"]["headers"]
        for k, v in headers.items():
            if "token" in k.lower() or "auth" in k.lower() or "session" in k.lower() or "cookie" in k.lower():
                auth_headers.add(f"{k}: {v}")

print("--- Potential Auth/Token/Cookie Headers Found ---")
for h in sorted(list(auth_headers)):
    print(h)
