import sys
import os
import pandas as pd
import json

sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')
from ai_utils import find_all_student_info_by_file

def simple_test():
    # ALL ENGLISH
    df = pd.DataFrame({
        'Course': ['BK18', 'BK19'],
        'Name': ['Huy', 'An']
    })
    
    # EXACT MATCH
    res = find_all_student_info_by_file(df, "Huy", "BK18")
    print(f"Exact match res: {len(res)}")
    
    # CASE INSENSITIVE
    res2 = find_all_student_info_by_file(df, "huy", "bk18")
    print(f"Case insensitive res: {len(res2)}")
    
    # FUZZY COURSE
    res3 = find_all_student_info_by_file(df, "huy", "BK-18")
    print(f"Fuzzy course res: {len(res3)}")

if __name__ == "__main__":
    simple_test()
