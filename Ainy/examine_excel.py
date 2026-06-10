import openpyxl
from openpyxl.utils import get_column_letter

# Open the Excel file
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)

# Check structure of each sheet
for sheet_name in wb.sheetnames[:3]:  # Check first 3 sheets
    ws = wb[sheet_name]
    print(f"\n{'='*100}")
    print(f"Sheet: {sheet_name}")
    print(f"{'='*100}")
    print(f"Max Row: {ws.max_row}, Max Col: {ws.max_column}")
    
    # Print header row (first 50 columns)
    print(f"\nHeader Row (First 50 columns):")
    for col in range(1, min(51, ws.max_column + 1)):
        cell = ws.cell(row=1, column=col)
        col_letter = get_column_letter(col)
        value = cell.value
        if value:
            print(f"  Col {col} ({col_letter}): {value}")
    
    # Print first few data rows with all columns
    print(f"\nFirst 3 data rows (all columns):")
    for row in range(2, min(5, ws.max_row + 1)):
        print(f"\n  Row {row}:")
        for col in range(1, min(51, ws.max_column + 1)):
            cell = ws.cell(row=row, column=col)
            col_letter = get_column_letter(col)
            value = cell.value
            if value:
                print(f"    Col {col} ({col_letter}): {value}")

wb.close()
