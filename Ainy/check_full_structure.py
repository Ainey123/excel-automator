import openpyxl
from openpyxl.utils import get_column_letter

# Open the Excel file
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)
ws = wb['Jan 2026']

# Check header row
print("HEADER ROW:")
for col in range(1, 50):
    cell = ws.cell(row=1, column=col)
    col_letter = get_column_letter(col)
    if cell.value:
        print(f"  Col {col:2d} ({col_letter}): {cell.value}")

print("\n" + "="*100)
print("DATA ROWS 141, 143, 144 - Columns M through AN (43 columns):")
print("="*100)

for row_num in [141, 143, 144]:
    print(f"\nRow {row_num}:")
    for col in range(1, 45):
        cell = ws.cell(row=row_num, column=col)
        col_letter = get_column_letter(col)
        value = cell.value
        if value and value != 'N/A':
            print(f"  {col_letter} (Col {col:2d}): {value}")

wb.close()
