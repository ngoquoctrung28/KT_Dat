import sys
import os

# Add project root to path
sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')

# Mock streamlit session state if needed, or just import function
import pandas as pd
import re
import json

def test_check_khoa_exists():
    from ai_utils import check_khoa_exists
    
    # Test cases
    test_courses = ["b01k18", "b.01k18", "B.01 K18", "b01 k18", "2498", "invalid"]
    
    print("Testing check_khoa_exists...")
    for course in test_courses:
        exists = check_khoa_exists(None, course)
        print(f"Course '{course}' exists: {exists}")

if __name__ == "__main__":
    # Create mock combined_df
    try:
        test_check_khoa_exists()
    except Exception as e:
        print(f"Error: {e}")
