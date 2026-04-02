import json
import re

with open("lms_network.json", "r", encoding="utf-8") as f:
    data = json.load(f)

print("Filtering for endpoints returning student theory data...")

matching_urls = set()
for entry in data:
    if "params" in entry and "request" in entry["params"]:
        req = entry["params"]["request"]
        url = req.get("url", "")
        method = req.get("method", "")
        # Look for keywords in URL that might indicate student listing or reports
        if any(kw in url.lower() for kw in ["report", "student", "class", "course", "hv", "ly-thuyet", "lms", "list"]):
            # Ignore pure JS/CSS/image requests
            if not any(url.endswith(ext) for ext in [".js", ".css", ".png", ".jpg", ".ttf", ".woff", ".woff2", ".js.map", ".html"]):
                matching_urls.add((method, url))

for method, url in sorted(list(matching_urls)):
    print(f"{method} {url}")
