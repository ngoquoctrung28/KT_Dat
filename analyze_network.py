
import json
import os

log_file = r"d:\Học Python\streamlit-app\lms_network.json"

def filter_backend_urls():
    try:
        if not os.path.exists(log_file):
            return f"File not found: {log_file}"
            
        urls = set()
        with open(log_file, "r", encoding="utf-8") as f:
            data = json.load(f)
            for event in data:
                method = event.get("method")
                params = event.get("params", {})
                url = ""
                if method == "Network.requestWillBeSent":
                    url = params.get("request", {}).get("url", "")
                elif method == "Network.responseReceived":
                    url = params.get("response", {}).get("url", "")
                
                if "staging-api.lotuslms.com" in url.lower():
                    urls.add(url)
        
        return sorted(list(urls))
    except Exception as e:
        return f"Error: {e}"

backend_urls = filter_backend_urls()
if isinstance(backend_urls, list):
    print(f"Found {len(backend_urls)} Backend URLs.")
    for url in backend_urls:
        print(url)
else:
    print(backend_urls)
