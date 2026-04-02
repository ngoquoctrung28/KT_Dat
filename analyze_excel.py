import pandas as pd
import sys

# Set encoding to avoid issues
sys.stdout.reconfigure(encoding='utf-8')

file_path = r'd:\Học Python\streamlit-app\Xác nhận HT khóa ghép.xlsx'
df_dict = pd.read_excel(file_path, sheet_name=None)

output_file = r'd:\Học Python\streamlit-app\excel_summary_utf8.txt'
with open(output_file, 'w', encoding='utf-8') as f:
    for name, df in df_dict.items():
        f.write(f"\n--- Sheet: {name} ---\n")
        f.write(f"Columns: {df.columns.tolist()}\n")
        f.write(f"Shape: {df.shape}\n")
        f.write(df.head(20).to_string())
        f.write("\n" + "-" * 50 + "\n")
