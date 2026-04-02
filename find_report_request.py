import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Searching for API calls with 'report' or 'hv' in them...")

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "api" in url and ("report" in url.lower() or "hv" in url.lower() or "student" in url.lower()):
            print(f"URL: {url}")
            # Try to see if we have response body info (rare in performance logs unless specialized)
            # But we can see the Request ID to match with other events
            req_id = entry["params"].get("requestId")
            print(f"  Method: {req.get('method')} | RequestId: {req_id}")

print("\nLooking for responses that might have large data...")
for entry in data:
    if entry.get("method") == "Network.responseReceived":
        resp = entry.get("params", {}).get("response", {})
        url = resp.get("url", "")
        if "api" in url:
            headers = resp.get("headers", {})
            content_length = headers.get("content-length") or headers.get("Content-Length")
            if content_length and int(content_length) > 1000:
                print(f"Large Response: {url} | Length: {content_length}")
