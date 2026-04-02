import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Filtering for authenticated API calls...")

# map request ids to urls
req_urls = {}
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        req_id = entry["params"].get("requestId")
        url = req.get("url", "")
        if req_id:
            req_urls[req_id] = url

for entry in data:
    if entry.get("method") == "Network.requestWillBeSentExtraInfo":
        req_id = entry.get("params", {}).get("requestId", "")
        url = req_urls.get(req_id, "")
        headers = entry.get("params", {}).get("headers", {})
        
        if "api/" in url and "site/get-information-by-domain" not in url:
            print(f"\n--- URL: {url} ---")
            for k, v in headers.items():
                # Don't print huge values like cookies unless they are short
                if len(str(v)) > 150:
                    print(f"  {k}: {str(v)[:50]}... (truncated)")
                else:
                    print(f"  {k}: {v}")
