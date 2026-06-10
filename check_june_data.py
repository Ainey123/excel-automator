import openpyxl
import os
from datetime import datetime

# Find the Excel file
excel_file = 'Customer Complaints & Payment Status 2026 ainy14.xlsx'
if not os.path.exists(excel_file):
    for f in os.listdir('.'):
        if 'ainy' in f.lower() and f.endswith('.xlsx'):
            excel_file = f
            break

print(f'Checking file: {excel_file}')
print()

try:
    wb = openpyxl.load_workbook(excel_file, data_only=True)
    ws = wb.active
    
    print(f'Sheet name: {ws.title}')
    print(f'Total rows: {ws.max_row}')
    print()
    
    # Get headers
    headers = []
    for col in range(1, ws.max_column + 1):
        headers.append(ws.cell(1, col).value)
    
    print(f'Columns: {headers}')
    print()
    
    # Count June entries
    june_count = 0
    last_10_rows = []
    
    for row in range(2, ws.max_row + 1):
        row_data = []
        for col in range(1, min(5, ws.max_column + 1)):
            row_data.append(ws.cell(row, col).value)
        
        date_val = row_data[1] if len(row_data) > 1 else None
        if date_val and isinstance(date_val, datetime) and date_val.month == 6:
            june_count += 1
        
        last_10_rows.append((row, row_data))
    
    print(f'Total June entries found: {june_count}')
    print()
    print('Last 10 rows (first 4 columns):')
    for row_num, row_data in last_10_rows[-10:]:
        print(f'  Row {row_num}: {row_data}')
        
except Exception as e:
    print(f'Error: {e}')
    import traceback
    traceback.print_exc()
