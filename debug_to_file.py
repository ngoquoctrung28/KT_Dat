import sys
import os
import pandas as pd
import json

# Add project root
sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')

def debug_to_file():
    from ai_utils import find_all_student_info_by_file, normalize_nfc
    
    df = pd.DataFrame({
        'Khóa': ['B.01 K18', 'C1K15', 'B2K120'],
        'Tên học viên': ['Nguyễn Văn A', 'Lê Minh Huy', 'Trần Thị B']
    })
    
    with open('name_cols_debug.txt', 'w', encoding='utf-8') as f:
        f.write(f"DF Columns: {list(df.columns)}\n")
        
        # Simulating find_all search for columns
        name_cols = [col for col in df.columns if any(kw in normalize_nfc(str(col)).lower() for kw in ['họ và tên', 'tên học viên', 'ten hoc vien', 'hovaten', 'tên', 'name', 'họ'])]
        f.write(f"Name Cols: {name_cols}\n")
        
        # Simulating exact match
        for col in name_cols:
            f.write(f"Checking Col: {col}\n")
            col_vals = df[col].tolist()
            f.write(f"Values: {col_vals}\n")
            
    # Try the real function
    res = find_all_student_info_by_file(df, "le minh huy", "b01k18")
    with open('results_debug.json', 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False)

if __name__ == "__main__":
    debug_to_file()
