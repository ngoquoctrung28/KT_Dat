import requests

url = "https://staging-api.lotuslms.com/api/v2/user/info?submit=1&_sand_ajax=1&_sand_platform=3&_sand_readmin=1&_sand_is_wan=false&_sand_domain=shlxcgdbcantho&_sand_session_id=1ec07e0d-9cd1-4abd-9b55-93e8ac9464de"

session = requests.Session()
resp = session.post(url, headers={"Accept": "application/json"})

print(f"Status: {resp.status_code}")
print(resp.text[:500])
