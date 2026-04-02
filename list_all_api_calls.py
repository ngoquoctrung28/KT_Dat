import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Listing ALL API calls directed to lotuslms...")

api_calls = []
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        if "lotuslms.com" in url:
            method = req.get("method")
            post_data = req.get("postData", "")
            api_calls.append((method, url, post_data))

for method, url, post_data in api_calls:
    print(f"{method} {url}")
    if post_data:
        # Just show the names of the fields in multipart
        import re
        fields = re.findall(r'name="([^"]+)"', post_data)
        if fields:
            print(f"  Fields: {fields}")
        else:
            print(f"  Raw: {post_data[:100]}")
    print("-" * 20)
