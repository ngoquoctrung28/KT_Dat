import requests
import json

url = "https://staging-api.lotuslms.com/conf/api/get?keys%5B%5D=admin_enrolment_plan_result_list_mode&keys%5B%5D=enrolment_plan_attributes&multiple=1&load_default=1&submit=1&_sand_ajax=1&_sand_platform=3&_sand_readmin=1&_sand_is_wan=false&_sand_ga_sessionToken=&_sand_ga_browserToken=&_sand_domain=shlxcgdbcantho&_sand_masked=&_sand_session_id=1ec07e0d-9cd1-4abd-9b55-93e8ac9464de&_sand_use_internal_network=0&allow_cache_api_cdn=1&_sand_user_agent=Mozilla/5.0%20(Windows%20NT%2010.0;%20Win64;%20x64)%20AppleWebKit/537.36%20(KHTML,%20like%20Gecko)%20Chrome/145.0.0.0%20Safari/537.36"

session = requests.Session()
resp = session.post(url, headers={"Accept": "application/json, text/plain, */*"})

print(f"Status: {resp.status_code}")
try:
    print(json.dumps(resp.json(), indent=2)[:500])
except Exception:
    print(resp.text[:500])
