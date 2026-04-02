import requests

url = "http://dat.taydo.store:55/js/loadPhienSQL.js"
resp = requests.get(url)
with open("loadPhienSQL.js", "w", encoding="utf-8") as f:
    f.write(resp.text)
print("JavaScript file downloaded to loadPhienSQL.js")
