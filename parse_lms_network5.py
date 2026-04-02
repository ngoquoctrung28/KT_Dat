import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Looking for possible authentication headers...")

headers_of_interest = set()
for entry in data:
    if entry.get("method") == "Network.requestWillBeSentExtraInfo":
        headers = entry.get("params", {}).get("headers", {})
        path = headers.get(":path", "")
        # Look for API requests
        if "api/" in path and "system-message" not in path and "log/" not in path:
            for k, v in headers.items():
                if k.lower() not in ["accept", "accept-encoding", "accept-language", "content-length", "content-type", "origin", "priority", "referer", "sec-ch-ua", "sec-ch-ua-mobile", "sec-ch-ua-platform", "sec-fetch-dest", "sec-fetch-mode", "sec-fetch-site", "user-agent", ":authority", ":method", ":path", ":scheme"]:
                    headers_of_interest.add(f"{k}: {v}")

for h in sorted(list(headers_of_interest)):
    print(h)
