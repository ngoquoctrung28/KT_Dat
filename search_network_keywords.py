import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

keywords = ["Ly thuyet", "Lý thuyết", "Ly+thuyet", "Ly%20thuyet", "hv30", "report"]

print("Searching for keywords in network logs...")

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        post_data = req.get("postData", "")
        for kw in keywords:
            if kw in url or (post_data and kw in post_data):
                print(f"Match found for '{kw}' in {url}")
                print(f"  Post Data: {post_data[:200]}")
