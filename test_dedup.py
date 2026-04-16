import sys
import os

# Add root to sys.path
sys.path.append(os.getcwd())

from core.dat_lookup import normalize_text

def test_new_dedup_logic():
    # Simulated search results for "Vinh" and "An"
    # Note that both have DIFFERENT 'id' but SAME 'cccd' and 'full_name'
    all_matches = [
        {
            'id': '5', 
            'cccd': '123456789', 
            'full_name': 'Phan Hữu Vinh', 
            'course': 'C1K15',
            'source': 'S1'
        },
        {
            'id': '12', 
            'cccd': '123456789', 
            'full_name': 'Phan Hữu Vinh', 
            'course': 'C1K15',
            'source': 'S1'
        }
    ]
    
    print("--- TESTING NEW DE-DUPLICATION LOGIC ---")
    unique_matches = []
    seen_keys = set()
    
    for m in all_matches:
        clean_cccd = str(m.get('cccd', '')).replace(" ", "").upper()
        norm_name = normalize_text(m.get('full_name', ''), accent_insensitive=True)
        norm_course = normalize_text(m.get('course', ''), accent_insensitive=True)
        
        unique_key = f"{clean_cccd}_{norm_name}_{norm_course}"
        # print(f"Key generated: {unique_key}") # Commented out to avoid Unicode issues in some terminals
        
        if unique_key not in seen_keys:
            unique_matches.append(m)
            seen_keys.add(unique_key)
            print("  Result: Kept")
        else:
            print("  Result: SKIPPED (Duplicate)")
            
    print(f"\nFinal count: {len(unique_matches)}")
    assert len(unique_matches) == 1, "De-duplication failed!"
    print("Test PASSED!")

if __name__ == "__main__":
    test_new_dedup_logic()
