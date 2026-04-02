import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Searching for UTF-8 encoded Vietnamese characters often found in student reports...")

keywords = ["\u00e3", "\u1ecdc", "\u00ea"] # ã, học, viên

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        post_data = req.get("postData", "")
        # search for any of these keywords
        for kw in keywords:
            if post_data and kw in post_data:
                print(f"Match found for '{kw}' in {url}")
                print(f"  Post Data Snippet: {post_data[:200]}")
                break
