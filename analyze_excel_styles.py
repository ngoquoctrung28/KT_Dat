import pandas as pd
import openpyxl

file_path = "Xác nhận HT khóa ghép.xlsx"

def analyze_styles(file_path):
    wb = openpyxl.load_workbook(file_path)
    with open("excel_styles_analysis.txt", "w", encoding="utf-8") as f:
        for sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
            f.write(f"\n--- Sheet: {sheet_name} ---\n")
            
            # Analyze column widths
            f.write("Column Widths:\n")
            for col_letter, col_dimension in ws.column_dimensions.items():
                f.write(f"  Col {col_letter}: Width={col_dimension.width}\n")
            
            # Analyze some row heights (first 10)
            f.write("First 10 Row Heights:\n")
            for i in range(1, 11):
                rd = ws.row_dimensions.get(i)
                height = rd.height if rd else "Default"
                f.write(f"  Row {i}: Height={height}\n")
            
            # Sample formatting of header cells (e.g., A4 or B1)
            f.write("Sample Cell Formatting:\n")
            for coord in ["A4", "B1", "B4"]:
                cell = ws[coord]
                if cell:
                    f.write(f"  Cell {coord}: Value={cell.value}, Font={cell.font.name}, Size={cell.font.sz}, Bold={cell.font.b}, Alignment={cell.alignment.horizontal}/{cell.alignment.vertical}, WrapText={cell.alignment.wrapText}\n")

if __name__ == "__main__":
    analyze_styles(file_path)
