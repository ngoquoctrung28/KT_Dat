import json

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Filtering for occurrences of the token '9488a_S3F8R'...")

token = "9488a_S3F8R"

for entry in data:
    msg_type = entry.get("method")
    params = entry.get("params", {})
    
    if msg_type == "Network.requestWillBeSent":
        req = params.get("request", {})
        url = req.get("url", "")
        headers = req.get("headers", {})
        post_data = req.get("postData", "")
        
        found = False
        if token in url:
            print(f"Token found in URL: {url}")
            found = True
        
        for k, v in headers.items():
            if token in str(v):
                print(f"Token found in Header RequestWillBeSent: {k}: {v}")
                found = True
                
        if post_data and token in str(post_data):
            print(f"Token found in postData of {url}")
            found = True
            
        if found:
            print(f"Request: {url}\nHeaders: {headers}\n")

    elif msg_type == "Network.requestWillBeSentExtraInfo":
        headers = params.get("headers", {})
        found = False
        for k, v in headers.items():
            if token in str(v):
                print(f"Token found in ExtraInfo Header: {k}: {v}")
                found = True
        
        if found:
            print(f"ExtraInfo Headers: {headers}\n")

print("Finished searching.")
