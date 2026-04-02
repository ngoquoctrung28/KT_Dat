import pandas as pd
import sys
import codecs
sys.stdout = codecs.getwriter('utf-8')(sys.stdout.detach())

from ai_utils import check_khoa_exists, find_student_info_by_file
import data_manager

df = data_manager.load_latest_combined_df()
if df is not None:
    print("ck84 exists?", check_khoa_exists(df, "ck84"))
    if not check_khoa_exists(df, "ck84"):
        print("ck84 not found. Let's check available files matching 'ck84':")
        if 'Nguồn_File' in df.columns:
            files = df['Nguồn_File'].unique().tolist()
            matching_files = [f for f in files if 'ck84' in f.lower().replace(' ', '').replace('.', '')]
            print("Files matching 'ck84':", matching_files)
else:
    print("No combined df found")
