import openpyxl
from openpyxl.utils import get_column_letter

# All invoices to search for
invoices_to_find = {
    '710', 'FES-BAL-878', 'FES-BAL-880', 'FES-BAL-881',
    'FES-BAL-820', 'FES-BAL-988', 'FES-BAL-1200', 'FES-BAL-1146',
    'FES-BAL-1004', 'FES-BAL-981', 'FES-BAL-982',
    'FES-BAL-1165', 'FES-BAL-1191', 'FES-BAL-1192', 'FES-BAL-1223',
    'FES-BAL-1140', 'FES-BAL-1148', 'FES-BAL-1175', 'FES-BAL-1184', 'FES-BAL-1185', 'FES-BAL-1196'
}

# Invoice matches with payment dates and source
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

print("Searching in both Column M (QUOTATION REF #) and Column Z (INVOICE #)...\n")

updates = []

# Check each relevant sheet
for sheet_name in ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']:
    if sheet_name not in wb.sheetnames:
        continue
    
    ws = wb[sheet_name]
    print(f"\nSheet: {sheet_name}")
    print("="*80)
    
    # Search columns M (13) and Z (26)
    for row in range(2, ws.max_row + 1):
        # Check column M (QUOTATION REF #)
        col_m = ws.cell(row=row, column=13).value
        # Check column Z (INVOICE #)
        col_z = ws.cell(row=row, column=26).value
        
        for check_value in [col_m, col_z]:
            if check_value:
                check_str = str(check_value).strip()
                if check_str in invoices_to_find:
                    match_info = invoice_matches[check_str]
                    
                    # Update columns 35-40 (AI-AN)
                    ws.cell(row=row, column=35).value = match_info['date']        # AI: RECEIVING DATE
                    ws.cell(row=row, column=36).value = 'FULL'                     # AJ: PAYMENT RECEIVED PARTIAL/FULL
                    ws.cell(row=row, column=37).value = 0                          # AK: REMAINING BALANCE
                    ws.cell(row=row, column=38).value = 'BAFL Alfalah Bank'        # AL: PAYMENT RECEIVED INTO
                    ws.cell(row=row, column=39).value = 'COMPLETED'                # AM: PAYMENT STATUS
                    ws.cell(row=row, column=40).value = 'BAFL IBFT (Alfalah to Other)'  # AN: MODE OF PAYMENT
                    
                    # Add new column 41 (AO) if not used, otherwise column 44 (AR)
                    # First check if column 41 (AO) is used for "FEEDBACK / REMARKS IF ANY"
                    # If so, we'll add to column 44 (AR)
                    ws.cell(row=row, column=44).value = match_info['source']  # AR: PAYMENT ADJUSTED FROM
                    
                    updates.append({
                        'sheet': sheet_name,
                        'row': row,
                        'invoice': check_str,
                        'column_found': 'M (QUOTATION REF #)' if check_value == col_m else 'Z (INVOICE #)',
                        'payment_date': match_info['date']
                    })
                    
                    print(f"✓ Row {row:3d}: {check_str:20s} (found in column {updates[-1]['column_found'].split()[0]}) → Updated AI{row}:AR{row}")

# Save the workbook
wb.save(file_path)

# Report
print(f"\n{'='*80}")
print(f"TOTAL ROWS UPDATED: {len(updates)}")
print(f"{'='*80}\n")

if updates:
    for i, upd in enumerate(updates, 1):
        print(f"{i}. Sheet: {upd['sheet']}")
        print(f"   Row: {upd['row']}")
        print(f"   Invoice: {upd['invoice']}")
        print(f"   Found in: {upd['column_found']}")
        print(f"   Payment Date: {upd['payment_date']}")
        print(f"   Cells Updated: AI{upd['row']}:AR{upd['row']}\n")

print(f"File saved successfully!")
print(f"Note: New column added at column 44 (AR) for 'PAYMENT ADJUSTED FROM'")

wb.close()
