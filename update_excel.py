import openpyxl
from openpyxl.utils import get_column_letter
from datetime import datetime

# Define invoice matches with payment dates and source
invoice_matches = {
    '710': {'date': '13-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-878': {'date': '01-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-880': {'date': '01-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-881': {'date': '01-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-820': {'date': '30-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-988': {'date': '30-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1200': {'date': '30-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1146': {'date': '30-Jan-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1004': {'date': '10-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-981': {'date': '10-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-982': {'date': '10-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1165': {'date': '13-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1191': {'date': '13-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1192': {'date': '13-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1223': {'date': '13-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1140': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1148': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1175': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1184': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1185': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
    'FES-BAL-1196': {'date': '27-Feb-26', 'source': 'From: fast enigneering - pament register_files.csv'},
}

# Open the Excel file
file_path = r'c:\Users\SL LAPTOP\Desktop\Ainy\Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)

# Track all updates
updates = []
total_updated = 0

# Process each sheet
for sheet_name in wb.sheetnames:
    ws = wb[sheet_name]
    print(f"\n{'='*80}")
    print(f"Processing sheet: {sheet_name}")
    print(f"{'='*80}")
    
    # Find invoice column (typically column 2 or nearby)
    # Let's first scan the header row to find the invoice column
    invoice_col = None
    for col in range(1, 50):
        cell_value = ws.cell(row=1, column=col).value
        if cell_value and isinstance(cell_value, str) and 'invoice' in cell_value.lower():
            invoice_col = col
            print(f"Found invoice column: {get_column_letter(col)} (Column {col})")
            break
    
    if not invoice_col:
        print(f"Warning: Could not find invoice column in sheet {sheet_name}")
        # Try column 2 as default
        invoice_col = 2
        print(f"Using default column {get_column_letter(invoice_col)} for invoices")
    
    # Scan all rows to find matching invoices
    for row_idx in range(2, ws.max_row + 1):
        invoice_cell = ws.cell(row=row_idx, column=invoice_col)
        invoice_value = invoice_cell.value
        
        if invoice_value:
            invoice_str = str(invoice_value).strip()
            
            # Check if this invoice is in our matches
            if invoice_str in invoice_matches:
                match_info = invoice_matches[invoice_str]
                
                # Update columns 35-40 (AI-AN in Excel notation)
                # Column 35 = AI (RECEIVING DATE)
                # Column 36 = AJ (PAYMENT RECEIVED PARTIAL/FULL)
                # Column 37 = AK (REMAINING BALANCE)
                # Column 38 = AL (PAYMENT RECEIVED INTO)
                # Column 39 = AM (PAYMENT STATUS)
                # Column 40 = AN (MODE OF PAYMENT)
                # Column 41 = AO (PAYMENT ADJUSTED FROM) - NEW
                
                ws.cell(row=row_idx, column=35).value = match_info['date']
                ws.cell(row=row_idx, column=36).value = 'FULL'
                ws.cell(row=row_idx, column=37).value = 0
                ws.cell(row=row_idx, column=38).value = 'BAFL Alfalah Bank'
                ws.cell(row=row_idx, column=39).value = 'COMPLETED'
                ws.cell(row=row_idx, column=40).value = 'BAFL IBFT (Alfalah to Other)'
                ws.cell(row=row_idx, column=41).value = match_info['source']
                
                # Record the update
                update_info = {
                    'sheet': sheet_name,
                    'row': row_idx,
                    'invoice': invoice_str,
                    'cells_updated': f"AI{row_idx}:AO{row_idx}",
                    'payment_date': match_info['date'],
                    'source': match_info['source']
                }
                updates.append(update_info)
                total_updated += 1
                
                print(f"✓ Row {row_idx}: Invoice {invoice_str}")
                print(f"  → Payment Date: {match_info['date']}")
                print(f"  → Cell Range: AI{row_idx}:AO{row_idx}")
                print(f"  → Source: {match_info['source']}")

# Save the workbook
wb.save(file_path)
print(f"\n{'='*80}")
print(f"FILE SAVED SUCCESSFULLY")
print(f"{'='*80}")

# Print summary
print(f"\nTOTAL ROWS UPDATED: {total_updated}")
print(f"\n{'='*80}")
print("DETAILED UPDATE REPORT:")
print(f"{'='*80}")

for i, update in enumerate(updates, 1):
    print(f"\n{i}. Sheet: {update['sheet']}")
    print(f"   Row: {update['row']}")
    print(f"   Invoice: {update['invoice']}")
    print(f"   Cells Updated: {update['cells_updated']}")
    print(f"   Payment Date: {update['payment_date']}")
    print(f"   Source: {update['source']}")

print(f"\n{'='*80}")
print(f"SUMMARY: Successfully updated {total_updated} rows across all sheets.")
print(f"{'='*80}")
