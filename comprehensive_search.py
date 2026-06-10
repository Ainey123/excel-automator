import openpyxl
from openpyxl.utils import get_column_letter

# Define invoice matches
invoices_to_find = {
    '710', 'FES-BAL-878', 'FES-BAL-880', 'FES-BAL-881',
    'FES-BAL-820', 'FES-BAL-988', 'FES-BAL-1200', 'FES-BAL-1146',
    'FES-BAL-1004', 'FES-BAL-981', 'FES-BAL-982',
    'FES-BAL-1165', 'FES-BAL-1191', 'FES-BAL-1192', 'FES-BAL-1223',
    'FES-BAL-1140', 'FES-BAL-1148', 'FES-BAL-1175', 'FES-BAL-1184', 'FES-BAL-1185', 'FES-BAL-1196'
}

# Open the Excel file
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path, data_only=False)

print("Searching for invoices across ALL sheets and ALL columns...")
print(f"Looking for: {', '.join(sorted(invoices_to_find))}\n")

found_anywhere = {}

for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    
    # Search all cells
    for row in range(1, ws.max_row + 1):
        for col in range(1, ws.max_column + 1):
            cell = ws.cell(row=row, column=col)
            if cell.value:
                cell_str = str(cell.value).strip()
                
                # Check if it matches any invoice
                if cell_str in invoices_to_find:
                    col_letter = get_column_letter(col)
                    key = f"{sheet_name}|{cell_str}"
                    if key not in found_anywhere:
                        found_anywhere[key] = []
                    found_anywhere[key].append(f"{col_letter}{row}")

wb.close()

if found_anywhere:
    print(f"Found {len(found_anywhere)} invoice matches:\n")
    for key, locations in sorted(found_anywhere.items()):
        sheet, invoice = key.split('|')
        print(f"  {invoice} in '{sheet}': {', '.join(locations)}")
else:
    print("NO invoices found in the Excel file!")
    print("\nThese invoices may not exist in the current version of the file.")
    print("They exist in the payment register CSV but not yet in the Excel complaint file.")

# Also get file info
print(f"\n\nFile Info:")
print(f"  File: {file_path}")
print(f"  Sheets: {', '.join(wb.sheetnames)}")
