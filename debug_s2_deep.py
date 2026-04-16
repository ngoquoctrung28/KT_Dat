import sys
import os

# Add current dir to path
sys.path.append(os.getcwd())

from dat_engine_pro import DatEnginePro, normalize_text

def run_deep_test():
    print("--- STARTING DEEP DIAGNOSTIC ---")
    engine = DatEnginePro()
    
    # 1. Test Server 2 Login
    print("\n1. Testing Server 2 Login...")
    login_ok = engine.s2.login()
    print(f"Login result: {login_ok}")
    if not login_ok:
        print("!! CRITICAL: Server 2 Login Failed.")
        return

    # 2. Test Server 2 Search
    search_term = "TRANG"
    print(f"\n2. Testing S2 Search for '{search_term}'...")
    raw_results = []
    try:
        for record in engine.s2.search_by_name(search_term):
            raw_results.append(record)
        print(f"Found {len(raw_results)} raw records.")
    except Exception as e:
        print(f"!! S2 Search Error: {e}")
        import traceback
        traceback.print_exc()

    # 3. Test Course Filtering
    ui_course = "H\u1ea0NG B2K54" # HẠNG B2K54
    print(f"\n3. Testing Filter for UI Course: '{ui_course}'")
    
    filtered_results = []
    f_course_norm = normalize_text(ui_course, accent_insensitive=True)
    print(f"Normalized UI Course: '{f_course_norm}'")
    
    for r in raw_results:
        r_course_norm = normalize_text(r['course'], accent_insensitive=True)
        print(f"  - Record Course: '{r['course']}' | Norm: '{r_course_norm}'")
        if f_course_norm in r_course_norm or r_course_norm in f_course_norm:
            print("    [MATCH FOUND]")
            filtered_results.append(r)
    
    print(f"\nFinal filtered results: {len(filtered_results)}")

if __name__ == "__main__":
    run_deep_test()
