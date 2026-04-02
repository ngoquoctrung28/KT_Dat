import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Searching for 'plan' or 'hv' or 'report' in network logs...")

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        post_data = req.get("postData", "")
        if any(kw in url.lower() for kw in ["plan", "hv", "report"]):
            print(f"URL: {url}")
            if post_data:
                print(f"  POST Data: {post_data[:500]}")
