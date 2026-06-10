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
wb = openpyxl.load_workbook(file_path)

# Check each sheet for matching invoices
for sheet_name in ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']:
    if sheet_name not in wb.sheetnames:
        print(f"Sheet '{sheet_name}' not found")
        continue
    
    ws = wb[sheet_name]
    print(f"\n{'='*100}")
    print(f"Sheet: {sheet_name}")
    print(f"{'='*100}")
    
    found_count = 0
    # Column Z (26) is INVOICE #
    for row in range(2, ws.max_row + 1):
        invoice_cell = ws.cell(row=row, column=26)  # Column Z
        if invoice_cell.value:
            invoice_str = str(invoice_cell.value).strip()
            
            # Check if matches
            if invoice_str in invoices_to_find:
                found_count += 1
                print(f"\nROW {row}: Invoice = {invoice_str}")
                # Show some context
                for col in [1, 2, 3, 26, 27, 35, 36, 39, 40]:  # A, B, C, Z, AA, AI, AJ, AM, AN
                    cell = ws.cell(row=row, column=col)
                    col_letter = get_column_letter(col)
                    print(f"  {col_letter}: {cell.value}")
    
    if found_count == 0:
        print("No matching invoices found in this sheet")
    else:
        print(f"\nFound {found_count} matching invoices in {sheet_name}")

# Also show sample invoices from each sheet
print(f"\n{'='*100}")
print("Sample invoices from each sheet (rows 2-20):")
print(f"{'='*100}")
for sheet_name in ['Jan 2026', 'Feb 2026', 'Mar 2026']:
    if sheet_name not in wb.sheetnames:
        continue
    ws = wb[sheet_name]
    print(f"\n{sheet_name}:")
    invoices = []
    for row in range(2, min(21, ws.max_row + 1)):
        invoice = ws.cell(row=row, column=26).value  # Column Z
        if invoice and invoice != 'N/A':
            invoices.append(f"  Row {row}: {invoice}")
    for inv in invoices[:10]:
        print(inv)

wb.close()
