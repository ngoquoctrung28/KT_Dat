"""Final test: Verify the full pipeline with course name passed."""
import sys, re
sys.path.insert(0, '.')
from dat_utils import DatScraper

# Replicate exactly what ai_utils.py now does
def test_fetch(khoa_short, cccd="", name=""):
    scraper = DatScraper()
    ok, _ = scraper.login()
    scraper.get_courses()
    
    search_course = "ALL"
    search_course_name = None

    if khoa_short and str(khoa_short).isdigit():
        search_course = str(khoa_short)
        search_course_name = scraper.courses.get(search_course)
    elif khoa_short:
        k_norm = re.sub(r'[^a-z0-9]', '', str(khoa_short).lower())
        for cid, cname in scraper.courses.items():
            cname_norm = re.sub(r'[^a-z0-9]', '', str(cname).lower())
            if k_norm and k_norm in cname_norm:
                search_course = cid
                search_course_name = cname
                break

    print(f"khoa_short='{khoa_short}' -> course={search_course}, course_name='{search_course_name}'")
    
    # Simulate search with course name
    if cccd:
        res, err = scraper.search_student(search_course, cccd, search_course_name)
        for r in res or []:
            if r.get('CCCD', '').replace(' ', '') == cccd.replace(' ', ''):
                return r
    if name:
        res, err = scraper.search_student(search_course, name, search_course_name)
        for r in res or []:
            return r
    return None

# Test with a course code like user would have
result = test_fetch("C1k15", name="Thu")
with open('dat_final_verify.txt', 'w', encoding='utf-8') as f:
    if result:
        f.write(f"Result found!\n")
        for k, v in result.items():
            f.write(f"  {k}: {v}\n")
    else:
        f.write("No result\n")
print("Done - check dat_final_verify.txt")
