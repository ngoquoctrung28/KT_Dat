import pandas as pd
import os
import sys

sys.stdout.reconfigure(encoding='utf-8')

file_path = r"d:\Học Python\streamlit-app\uploaded_files\bao cao 1- BK08.xls"

def debug_xls(path):
    print(f"DEBUG: Starting analysis for {os.path.basename(path)}")
    try:
        raw_df = pd.read_excel(path, engine='xlrd', header=None)
        
        # Tiêu đề tìm thấy ở dòng 8 (index 8)
        header_row_idx = 8
        print(f"DEBUG: Using header row {header_row_idx}")
        
        # Read with header and dtype=str
        df = pd.read_excel(path, engine='xlrd', header=header_row_idx, dtype=str)
        print(f"DEBUG: columns found: {df.columns.tolist()}")
        
        print("\n--- Rows 0-5 ---")
        for i, row in df.head(5).iterrows():
            print(f"Row {i}: {row.to_dict()}")
            
        # Check specific columns identified by user reported errors
        # Address: "Nôi cö truù"
        # CCCD: "Soá CCCD/HC"
        
        cccd_col = None
        addr_col = None
        
        for col in df.columns:
            c_low = str(col).lower()
            if 'cccd' in c_low: cccd_col = col
            if 'cö truù' in c_low or 'truù' in c_low: addr_col = col

        if cccd_col:
            print(f"\nCCCD Column detected as '{cccd_col}'")
            values = df[cccd_col].head(10).tolist()
            print(f"Values: {values}")
            for v in values:
                if pd.notna(v):
                    print(f"  v='{v}', starts_with_0={str(v).startswith('0')}, ends_with_dot_0={str(v).endswith('.0')}")

        if addr_col:
            print(f"\nAddress Column detected as '{addr_col}'")
            print(f"Values: {df[addr_col].head(5).tolist()}")
        else:
            print("\nAddress column NOT detected by keywords 'cö truù' or 'truù'")

    except Exception as e:
        print(f"DEBUG: EXCEPTION: {e}")

debug_xls(file_path)
