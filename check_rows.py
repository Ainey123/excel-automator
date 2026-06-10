import openpyxl
from openpyxl.utils import get_column_letter

# Open the Excel file
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)
ws = wb['Jan 2026']

# Check rows 141, 143, 144
print("Checking rows where invoices were found in column M:\n")

for row_num in [141, 143, 144]:
    print(f"\n{'='*100}")
    print(f"Row {row_num}:")
    print(f"{'='*100}")
    
    # Show all columns
    for col in range(1, min(50, ws.max_column + 1)):
        cell = ws.cell(row=row_num, column=col)
        col_letter = get_column_letter(col)
        value = cell.value
        if value:
            print(f"  {col_letter} (Col {col}): {value}")

wb.close()
