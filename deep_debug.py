import sys
import os
import pandas as pd
import unicodedata

# Add project root
sys.path.append(r'd:\Học Python\streamlit-app\KT_Dat')

from ai_utils import normalize_name, remove_accents, normalize_nfc

def deep_debug():
    val = "Lê Minh Huy"
    query = "le minh huy"
    
    norm_val = normalize_name(val)
    norm_query = normalize_name(query)
    
    acc_val = remove_accents(norm_val)
    acc_query = remove_accents(norm_query)
    
    print(f"Value: '{val}' -> Norm: '{norm_val}' -> Acc: '{acc_val}'")
    print(f"Query: '{query}' -> Norm: '{norm_query}' -> Acc: '{acc_query}'")
    print(f"Match: {acc_val == acc_query}")
    
    if acc_val != acc_query:
        print("Mismatched characters:")
        for i, (c1, c2) in enumerate(zip(acc_val, acc_query)):
            if c1 != c2:
                print(f"Pos {i}: '{c1}' (U+{ord(c1):04x}) != '{c2}' (U+{ord(c2):04x})")

if __name__ == "__main__":
    deep_debug()
