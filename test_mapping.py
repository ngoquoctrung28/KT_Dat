import json

def test_match():
    with open('courses.json', 'r', encoding='utf-8') as f:
        courses = json.load(f)
        
    short_codes = ["Bk08", "bK10", "c1k05", "B01K15"]
    
    for short_code in short_codes:
        normalized_short = short_code.upper().replace(" ", "").replace("-", "")
        # Also generate version with dot for B01 -> B.01
        normalized_short_dot = normalized_short.replace("B01", "B.01")
        
        found = False
        for uid, full_name in courses.items():
            normalized_full = full_name.upper().replace(" ", "").replace("-", "")
            if normalized_short in normalized_full or normalized_short_dot in normalized_full:
                print(f"Match: {short_code} -> {full_name}")
                found = True
                break
        if not found:
            print(f"No match for {short_code}")

if __name__ == '__main__':
    test_match()
