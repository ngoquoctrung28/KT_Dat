import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Looking for POST requests related to login...")

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        method = req.get("method", "")
        if method == "POST":
            print(f"POST {url}")
            post_data = req.get("postData", "")
            if post_data:
                print(f"  Payload: {post_data[:200]}")
