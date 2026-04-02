import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Searching for 'hv30' in all network log entries...")

for entry in data:
    entry_str = json.dumps(entry, ensure_ascii=False)
    if "hv30" in entry_str:
        # Match found! Let's print the relevant part
        if "params" in entry and "request" in entry["params"]:
            req = entry["params"]["request"]
            print(f"URL: {req.get('url')}")
            print(f"Method: {req.get('method')}")
            print(f"Payload excerpt: {str(req.get('postData'))[:500]}")
        elif "params" in entry and "response" in entry["params"]:
            resp = entry["params"]["response"]
            print(f"Response URL: {resp.get('url')}")
        else:
            print(f"Found match in entry type: {entry.get('method')}")
            # print(entry_str[:500])
