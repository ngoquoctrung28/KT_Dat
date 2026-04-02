import json
from dat_utils import DatScraper

scraper = DatScraper()
if scraper.login()[0]:
    # Let's get the JS that performs the search
    response = scraper.session.get("http://dat.taydo.store:55/js/loadPhienSQL.js")
    with open("loadPhienSQL.js", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Done")
else:
    print("Login failed")
