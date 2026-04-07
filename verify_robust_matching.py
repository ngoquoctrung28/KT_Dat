import sys
import os
import unicodedata
import pandas as pd

# Add project root
sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')

def test_robust_matching():
    from ai_utils import normalize_name, remove_accents, find_all_student_info_by_file, check_khoa_exists
    
    print("--- 1. Testing Unicode Normalization ---")
    name_nfc = "Lê Minh Huy" # NFC
    name_nfd = unicodedata.normalize('NFD', name_nfc)
    
    print(f"NFC length: {len(name_nfc)}, NFD length: {len(name_nfd)}")
    norm_nfc = normalize_name(name_nfc)
    norm_nfd = normalize_name(name_nfd)
    print(f"Normalized NFC: {norm_nfc} (len {len(norm_nfc)})")
    print(f"Normalized NFD: {norm_nfd} (len {len(norm_nfd)})")
    print(f"Match: {norm_nfc == norm_nfd}")
    
    print("\n--- 2. Testing Case & Accent Insensitivity ---")
    input_name = "le minh huy"
    target_name = "Lê Minh Huy"
    
    print(f"Input: '{input_name}', Target: '{target_name}'")
    print(f"Direct normalized match: {normalize_name(input_name) == normalize_name(target_name)}")
    print(f"Accent-insensitive match: {remove_accents(normalize_name(input_name)) == remove_accents(normalize_name(target_name))}")

    print("\n--- 3. Testing Course Key Flexibility ---")
    # Mock combined_df
    df = pd.DataFrame({
        'Khóa': ['B.01 K18', 'C1K15', 'B2K120'],
        'Tên học viên': ['Nguyễn Văn A', 'Lê Minh Huy', 'Trần Thị B']
    })
    
    test_keys = ["b01k18", "B.01 K18", "b.01-k18", "B01K18"]
    for key in test_keys:
        exists = check_khoa_exists(df, key)
        print(f"Key '{key}' found: {exists}")

    print("\n--- 4. Testing find_all_student_info_by_file (Stage 2) ---")
    # Search for "le minh huy" (no accents) when database has "Lê Minh Huy"
    results = find_all_student_info_by_file(df, "le minh huy", "b01k18")
    print(f"Search 'le minh huy' in 'b01k18' results count: {len(results)}")
    if results:
        print(f"Found name: {results[0].get('Tên học viên')}")

if __name__ == "__main__":
    test_robust_matching()
