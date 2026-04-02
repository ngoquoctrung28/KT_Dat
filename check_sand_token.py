import json
import re

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        post_data = req.get("postData", "")
        if post_data and 'name="_sand_token"' in post_data:
            print(f"Token found in payload of {req.get('url')}!")
            print(f"Payload excerpt: {post_data[:500]}")
            break
