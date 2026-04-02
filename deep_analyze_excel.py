import pandas as pd
import openpyxl

file_path = "Xác nhận HT khóa ghép.xlsx"

def deep_analyze_headers(file_path):
    wb = openpyxl.load_workbook(file_path, data_only=True)
    with open("excel_deep_header_analysis.txt", "w", encoding="utf-8") as f:
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            f.write(f"\n=== Sheet: {sheet_name} ===\n")
            
            # Read first 10 rows to see the header structure
            for r in range(1, 11):
                row_data = []
                for c in range(1, ws.max_column + 1):
                    cell = ws.cell(row=r, column=c)
                    val = cell.value
                    
                    # Check if it's a merged cell
                    is_merged = False
                    for merged_range in ws.merged_cells.ranges:
                        if cell.coordinate in merged_range:
                            is_merged = True
                            # Use the top-left value of the merged range
                            top_left = ws.cell(row=merged_range.min_row, column=merged_range.min_col).value
                            val = f"[Merged with {merged_range.coord}: {top_left}]"
                            break
                    
                    row_data.append(str(val))
                f.write(f"Row {r}: {' | '.join(row_data)}\n")

if __name__ == "__main__":
    deep_analyze_headers(file_path)
