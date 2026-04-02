import json
from dat_utils import DatScraper

scraper = DatScraper()
if scraper.login()[0]:
    courses = scraper.get_courses()
    course_id = list(courses.keys())[1] # pick a specific course
    response = scraper.session.post(scraper.API_URL, data={'submitGetHV': course_id, 'DsKhoaHoc': course_id, 'MaDK': '092206005131'})
    with open("raw_html2.html", "w", encoding="utf-8") as f:
        f.write(response.text)
    print("Done")
else:
    print("Login failed")
