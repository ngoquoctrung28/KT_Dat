import requests
import re
import json

school = "shlxcgdbcantho"
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}
session = requests.Session()

# Fetch the main JS file or teacher page to find the bundle URLs
print("Fetching /teacher to find JS bundles...")
resp = session.get(f"https://{school}.huelms.com/teacher", headers=headers)
html = resp.text

# Find all JS files
js_files = re.findall(r'src="(/static/js/[^"]+\.js)"', html)
print(f"Found {len(js_files)} JS bundles.")

api_endpoints = set()

# Download each JS file and look for popular API endpoints
for js_file in js_files:
    js_url = f"https://{school}.huelms.com{js_file}"
    try:
        r = session.get(js_url, headers=headers)
        content = r.text
        # search for API endpoints like api/...
        matches = re.findall(r'["\'](/[^"\'\n]*/api/[^"\'\n]+)["\']', content)
        for m in matches:
            api_endpoints.add(m)
        matches2 = re.findall(r'["\']([a-zA-Z0-9_\-]+/api/[a-zA-Z0-9_\-]+)["\']', content)
        for m in matches2:
            api_endpoints.add(m)
    except Exception as e:
        print(f"Error fetching {js_url}: {e}")

print("\n--- Potential API Endpoints Found ---")
for api in sorted(list(api_endpoints)):
    print(api)
