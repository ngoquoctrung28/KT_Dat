import sys
import os
import unicodedata
import pandas as pd

# Add project root
sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')

def debug_find_all():
    from ai_utils import find_all_student_info_by_file, normalize_name, remove_accents
    
    df = pd.DataFrame({
        'Khóa': ['B.01 K18', 'C1K15', 'B2K120'],
        'Tên học viên': ['Nguyễn Văn A', 'Lê Minh Huy', 'Trần Thị B']
    })
    
    print("\n--- Debugging find_all_student_info_by_file ---")
    name = "le minh huy"
    khoa_name = "b01k18"
    
    n = normalize_name(name)
    n_no_accent = remove_accents(n)
    k_norm = "b01k18" # normalized
    
    print(f"Searching for name: '{name}' (normalized: '{n}', no_accent: '{n_no_accent}')")
    print(f"Searching in course key: '{khoa_name}' (normalized: '{k_norm}')")
    
    # Simulating the function
    course_cols = [c for c in df.columns if any(kw in str(c).lower() for kw in ['file', 'nguồn', 'khoá', 'khóa'])]
    print(f"Course columns found: {course_cols}")
    
    course_mask = pd.Series(False, index=df.index)
    for col in course_cols:
        col_vals_norm = df[col].astype(str).str.replace(r'[^a-zA-Z0-9]', '', regex=True).str.lower()
        print(f"Column '{col}' normalized values: {col_vals_norm.tolist()}")
        course_mask |= col_vals_norm.str.contains(k_norm, regex=False, na=False)
    
    print(f"Course mask: {course_mask.tolist()}")
    df_search = df[course_mask]
    print(f"Rows in df_search: {len(df_search)}")
    
    name_cols = [col for col in df_search.columns if any(kw in str(col).lower() for kw in ['họ và tên', 'tên học viên', 'ten hoc vien', 'hovaten', 'tên', 'name', 'họ'])]
    print(f"Name columns found: {name_cols}")
    
    for col in name_cols:
        col_names_norm = df_search[col].apply(normalize_name)
        print(f"Column '{col}' normalized names: {col_names_norm.tolist()}")
        matches = df_search[col_names_norm == n]
        print(f"Matches for stage 1 (exact): {len(matches)}")
        
        col_names_no_accent = col_names_norm.apply(remove_accents)
        print(f"Column '{col}' no-accent names: {col_names_no_accent.tolist()}")
        matches_fuzzy = df_search[col_names_no_accent == n_no_accent]
        print(f"Matches for stage 2 (fuzzy): {len(matches_fuzzy)}")

if __name__ == "__main__":
    debug_find_all()
