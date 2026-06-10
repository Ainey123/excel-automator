import openpyxl
from openpyxl.styles import PatternFill
from datetime import datetime

# Load the Excel file
file_path = 'Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx'
wb = openpyxl.load_workbook(file_path)

# Payment data mapping: Invoice # -> (Payment Date, BAFL Register)
payment_data = {
    # January 01-Jan-26 Payments
    '710': ('13-Jan-26', 'BAFL Payment Register - Payment No 260001529'),
    'FES-BAL-878': ('01-Jan-26', 'BAFL Payment Register - Payment No 260000005'),
    'FES-BAL-880': ('01-Jan-26', 'BAFL Payment Register - Payment No 260000005'),
    'FES-BAL-881': ('01-Jan-26', 'BAFL Payment Register - Payment No 260000005'),
    
    # January 30-Jan-26 Payments
    'FES-BAL-820': ('30-Jan-26', 'BAFL Payment Register - Payment No 260003254'),
    'FES-BAL-988': ('30-Jan-26', 'BAFL Payment Register - Payment No 260003254'),
    'FES-BAL-1200': ('30-Jan-26', 'BAFL Payment Register - Payment No 260003254'),
    'FES-BAL-1146': ('30-Jan-26', 'BAFL Payment Register - Payment No 260003254'),
    
    # February 10-Feb-26 Payments
    'FES-BAL-1004': ('10-Feb-26', 'BAFL Payment Register - Payment No 260004536'),
    'FES-BAL-981': ('10-Feb-26', 'BAFL Payment Register - Payment No 260004536'),
    'FES-BAL-982': ('10-Feb-26', 'BAFL Payment Register - Payment No 260004536'),
    
    # February 13-Feb-26 Payments
    'FES-BAL-1165': ('13-Feb-26', 'BAFL Payment Register - Payment No 260005140'),
    'FES-BAL-1191': ('13-Feb-26', 'BAFL Payment Register - Payment No 260005140'),
    'FES-BAL-1192': ('13-Feb-26', 'BAFL Payment Register - Payment No 260005140'),
    'FES-BAL-1223': ('13-Feb-26', 'BAFL Payment Register - Payment No 260005140'),
    
    # February 27-Feb-26 Payments
    'FES-BAL-1140': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
    'FES-BAL-1148': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
    'FES-BAL-1175': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
    'FES-BAL-1184': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
    'FES-BAL-1185': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
    'FES-BAL-1196': ('27-Feb-26', 'BAFL Payment Register - Payment No 260006272'),
}

# Track updates
updates_summary = {sheet: {'updated': 0, 'found': 0} for sheet in wb.sheetnames}

# Process each sheet
for sheet_name in wb.sheetnames:
    if sheet_name == 'Summary Sheet' or sheet_name == 'Sheet5':
        continue
        
    ws = wb[sheet_name]
    print(f"\n=== Processing Sheet: {sheet_name} ===")
    
    # Find the header row and column positions
    headers = {}
    for col in range(1, ws.max_column + 1):
        header_value = ws.cell(row=1, column=col).value
        if header_value:
            headers[header_value] = col
    
    print(f"Found headers: {list(headers.keys())[:15]}...")
    
    # Columns we need (adjust based on actual structure)
    invoice_col = headers.get('INVOICE #', 26)
    receiving_date_col = headers.get('RECEIVING DATE', 35)
    payment_partial_col = headers.get('PAYMENT RECEIVED PARTIAL / FULL', 36)
    remaining_balance_col = headers.get('REMAINING BALANCE', 37)
    payment_received_into_col = headers.get('PAYMENT RECEIVED INTO', 38)
    payment_status_col = headers.get('PAYMENT STATUS', 39)
    mode_of_payment_col = headers.get('MODE OF PAYMENT', 40)
    
    # Add new column for source if it doesn't exist
    source_col = ws.max_column + 1 if 'PAYMENT ADJUSTED FROM' not in headers else headers.get('PAYMENT ADJUSTED FROM')
    
    # Add header for new column if needed
    if 'PAYMENT ADJUSTED FROM' not in headers:
        ws.cell(row=1, column=source_col).value = 'PAYMENT ADJUSTED FROM'
    
    # Process each row
    for row in range(2, ws.max_row + 1):
        invoice_no = ws.cell(row=row, column=invoice_col).value
        
        if invoice_no and str(invoice_no).strip() in payment_data:
            invoice_key = str(invoice_no).strip()
            payment_date, source_info = payment_data[invoice_key]
            
            # Update the cells
            ws.cell(row=row, column=receiving_date_col).value = payment_date
            ws.cell(row=row, column=payment_partial_col).value = 'FULL'
            ws.cell(row=row, column=remaining_balance_col).value = 0
            ws.cell(row=row, column=payment_received_into_col).value = 'BAFL Alfalah Bank'
            ws.cell(row=row, column=payment_status_col).value = 'COMPLETED'
            ws.cell(row=row, column=mode_of_payment_col).value = 'BAFL IBFT (Alfalah to Other)'
            ws.cell(row=row, column=source_col).value = source_info
            
            # Add highlight fill to show updated cell
            light_green_fill = PatternFill(start_color='C6EFCE', end_color='C6EFCE', fill_type='solid')
            ws.cell(row=row, column=receiving_date_col).fill = light_green_fill
            
            updates_summary[sheet_name]['updated'] += 1
            updates_summary[sheet_name]['found'] += 1
            
            print(f"✓ Row {row}: Invoice {invoice_key} → Payment Date: {payment_date}")

# Save the updated file
wb.save(file_path)
print("\n" + "="*70)
print("SUMMARY OF UPDATES")
print("="*70)

total_updated = 0
for sheet_name, stats in updates_summary.items():
    if stats['found'] > 0:
        print(f"{sheet_name}: {stats['updated']} rows updated")
        total_updated += stats['updated']

print(f"\nTOTAL ROWS UPDATED: {total_updated}")
print(f"\n✓ File saved: {file_path}")
print("\nNEW COLUMN ADDED: 'PAYMENT ADJUSTED FROM' (Column {})".format(ws.max_column))
print("\nAll payment information has been populated with:")
print("  - Receiving Date (from BAFL Payment Register)")
print("  - Payment Status: COMPLETED")
print("  - Payment Into: BAFL Alfalah Bank")
print("  - Mode of Payment: BAFL IBFT (Alfalah to Other)")
print("  - Source Information (which payment register record)")
