import json
from dat_utils import DatScraper

scraper = DatScraper()
success, msg = scraper.login()

if success:
    courses = scraper.get_courses()
    if courses:
        for course_id, course_name in courses.items():
            print(f"Testing raw post for course: {course_id}")
            
            payload = {
                'submitGetHV': course_id,
                'DsKhoaHoc': course_id,
                'MaDK': ''
            }
            
            res = scraper.session.post("http://dat.taydo.store:55/getHvSoNhieu.php", data=payload)
            if "Khong tim thay hoc vien" not in res.text and len(res.text) > 100:
                print(f"SUCCESS! Found data for course {course_id}, length {len(res.text)}")
                break
        else:
            print("No students found in any course.")
    else:
        print("Failed to fetch courses.")
else:
    print("Login failed")
