import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

session_id = "989b1ce9-a99a-4545-b63d-f56fc28051c1"

print(f"Searching for {session_id} in responses...")

for entry in data:
    if entry.get("method") == "Network.responseReceived":
        resp = entry.get("params", {}).get("response", {})
        url = resp.get("url", "")
        headers = resp.get("headers", {})
        if session_id in str(headers):
            print(f"Found in headers of {url}")
            
    if entry.get("method") == "Network.dataReceived":
        # We can't directly read response bodies from standard performance logs without turning on ExtraInfo capturing bodies,
        # but let's see if there's any trace.
        pass
        
print("Searching for where it first appears in requests...")
first_req = None
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        post_data = req.get("postData", "")
        if session_id in url or session_id in post_data:
            first_req = url
            break
            
print(f"First appearance in request: {first_req}")
