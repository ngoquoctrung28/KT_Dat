import pandas as pd
from ai_utils import check_khoa_exists, find_student_info_by_file

df = pd.DataFrame({
    'Nguồn_File': ['@bao cao 1 C1K01.1.xls', 'another file.xlsx'],
    'Họ và tên': ['Nguyen Van A', 'Tran Thi B']
})

print("Khoa exists?", check_khoa_exists(df, "C1k01"))
info = find_student_info_by_file(df, "Nguyen Van A", "C1k01")
print("Found info:", info is not None)
print("File content after replace lower:", df['Nguồn_File'].astype(str).str.replace(' ', '').str.lower())
