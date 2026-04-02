import json
import re

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Extracting all form-data keys from postData...")

form_keys = set()
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        post_data = req.get("postData", "")
        if post_data:
            # find all name="..."
            matches = re.findall(r'name="([^"]+)"', post_data)
            for m in matches:
                form_keys.add(m)
                
            # also check if the token '9488a_S3F8R' is in postData
            if "9488a_" in post_data:
                print(f"Token found in payload of {req.get('url')}! Payload: {post_data[:200]}")

print("--- Unique Form Data Keys ---")
for k in sorted(list(form_keys)):
    print(k)
