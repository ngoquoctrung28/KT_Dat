import sys
import os

# Add root to sys.path
sys.path.append(os.getcwd())

from dat_engine_pro import DatEnginePro

def debug_search():
    engine = DatEnginePro()
    search_queries = ["Vinh", "An"]
    course_filter = "C1K15"
    
    all_matches = []
    
    for q in search_queries:
        print(f"Searching for: {q}")
        results = engine.get_student_data(q, course_filter=course_filter)
        print(f"Found {len(results)} results")
        for r in results:
            print(f"  - {r['full_name']} (ID: {r['id']}, Course: {r['course']}, Source: {r['source']})")
        all_matches.extend(results)
    
    print("\n--- DE-DUPLICATION CHECK ---")
    unique_matches = []
    seen_keys = set()
    for m in all_matches:
        clean_id = str(m.get('id', '')).strip().upper()
        clean_course = str(m.get('course', '')).strip().upper()
        unique_key = f"{clean_id}_{clean_course}"
        
        print(f"Item: {m['full_name']} | ID: {m['id']} | Course: {m['course']} | Key: {unique_key}")
        
        if unique_key not in seen_keys:
            unique_matches.append(m)
            seen_keys.add(unique_key)
            print("  Result: Kept")
        else:
            print("  Result: SKIPPED (Duplicate)")
            
    print(f"\nFinal unique count: {len(unique_matches)}")

if __name__ == "__main__":
    debug_search()
