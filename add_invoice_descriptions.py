import pandas as pd
import openpyxl
import os
from datetime import datetime

base_path = r"c:\Users\SL LAPTOP\Desktop\DAILY TASK"

def normalize_date(date_str):
    """Convert various date formats to DD-MM-YYYY"""
    if not date_str:
        return None
    
    date_str = str(date_str).strip()
    
    # Try parsing different formats
    formats = [
        '%d-%m-%Y',      # 02-01-2026
        '%d-%b-%Y',      # 14-Jan-2026
        '%d/%m/%Y',      # 02/01/2026
    ]
    
    for fmt in formats:
        try:
            dt = datetime.strptime(date_str, fmt)
            return dt.strftime('%d-%m-%Y')
        except:
            pass
    
    return None

# Read adjusted and unadjusted files with invoice information
print("Reading source files with invoice information...")

adjusted_alfalah = pd.read_excel(os.path.join(base_path, "Adjusted amount of alfalah.xlsx"), skiprows=1)
adjusted_ubl = pd.read_excel(os.path.join(base_path, "Adhusted_amount of ubl.xlsx"), header=None)
adjusted_ubl.columns = ['Date', 'Description', 'Credit Amount', 'Invoice Refs']

unadjusted_alfalah = pd.read_excel(os.path.join(base_path, "unajusted amount of alfalah.xlsx"), skiprows=1)
unadjusted_ubl = pd.read_excel(os.path.join(base_path, "unadjusted_amount of ubl.xlsx"))

# Create dictionaries mapping (Date, Amount) to invoice numbers
print("Creating invoice lookup dictionaries...")

invoice_lookup = {}

# Adjusted Alfalah
for _, row in adjusted_alfalah.iterrows():
    try:
        date_normalized = normalize_date(row['Date'])
        amount = float(row['Credit Amount'])
        invoice = row['Invoice No(s)']
        if date_normalized and invoice:
            key = (date_normalized, amount)
            invoice_lookup[key] = f"[Adj-ALF] {invoice}"
    except:
        pass

# Adjusted UBL
for _, row in adjusted_ubl.iterrows():
    try:
        date_normalized = normalize_date(row['Date'])
        amount = float(row['Credit Amount']) if pd.notna(row['Credit Amount']) else None
        invoice = row['Invoice Refs']
        if date_normalized and amount and invoice and pd.notna(invoice):
            key = (date_normalized, amount)
            invoice_lookup[key] = f"[Adj-UBL] {invoice}"
    except:
        pass

# Unadjusted Alfalah
for _, row in unadjusted_alfalah.iterrows():
    try:
        date_normalized = normalize_date(row['Date'])
        amount = float(row['Credit Amount'])
        # Use the description field for reference
        desc = row['Description']
        if date_normalized and desc:
            key = (date_normalized, amount)
            if key not in invoice_lookup:
                invoice_lookup[key] = f"[Unaj-ALF] {str(desc)[:50]}"
    except:
        pass

# Unadjusted UBL
for _, row in unadjusted_ubl.iterrows():
    try:
        date_normalized = normalize_date(row['Date'])
        amount = float(row['Credit Amount']) if pd.notna(row['Credit Amount']) else None
        invoice = row.get('UBL Invoice Refs')
        if date_normalized and amount:
            key = (date_normalized, amount)
            if key not in invoice_lookup and invoice and pd.notna(invoice):
                invoice_lookup[key] = f"[Unaj-UBL] {invoice}"
    except:
        pass

print(f"Created {len(invoice_lookup)} invoice mappings")

# Update the backup file
print("\nUpdating backup file with invoice descriptions...")
backup_file_path = os.path.join(base_path, "Alfalah and ubl bank statement_BACKUP.xlsx")
wb = openpyxl.load_workbook(backup_file_path)

for sheet_name in ['Sheet1', 'Sheet2']:
    if sheet_name not in wb.sheetnames:
        continue
    
    ws = wb[sheet_name]
    print(f"\nProcessing {sheet_name}...")
    
    # Add description column header
    # For Sheet1, add in column 8; for Sheet2, add in column 9
    if sheet_name == 'Sheet1':
        desc_col = 8
        header_row = 2
    else:
        desc_col = 9
        header_row = 1
    
    ws.cell(header_row, desc_col).value = "Invoice Description"
    
    # Process data rows
    start_row = 3 if sheet_name == 'Sheet1' else 2
    matched_count = 0
    
    for row_num in range(start_row, ws.max_row + 1):
        date_cell = ws.cell(row_num, 1)
        credit_cell = ws.cell(row_num, 4)
        desc_cell = ws.cell(row_num, desc_col)
        
        date_val = date_cell.value
        credit_val = credit_cell.value
        
        # Skip if no date or no credit amount
        if not date_val or credit_val is None:
            continue
        
        # Skip if credit amount is not numeric
        if not isinstance(credit_val, (int, float)):
            continue
        
        try:
            date_normalized = normalize_date(date_val)
            if not date_normalized:
                continue
            
            amount = float(credit_val)
            key = (date_normalized, amount)
            
            # Check if we have invoice info for this transaction
            if key in invoice_lookup:
                desc_cell.value = invoice_lookup[key]
                matched_count += 1
            
            if row_num % 500 == 0:
                print(f"  Processed row {row_num}, matched {matched_count}")
        except Exception as e:
            continue
    
    print(f"  {sheet_name}: Added invoice descriptions to {matched_count} rows")

# Save the updated backup file
wb.save(backup_file_path)
print(f"\n{'='*80}")
print(f"Backup file updated successfully!")
print(f"File: {backup_file_path}")
print(f"New columns added:")
print(f"  Sheet1: Column H - Invoice Description")
print(f"  Sheet2: Column I - Invoice Description")

# Show sample
print(f"\n{'='*80}")
print("Sample entries with invoice descriptions:")
print("-"*80)

wb = openpyxl.load_workbook(backup_file_path)
ws = wb['Sheet2']

sample_count = 0
for row_num in range(2, min(ws.max_row + 1, 100)):
    desc_val = ws.cell(row_num, 9).value
    if desc_val:
        date_val = ws.cell(row_num, 1).value
        credit_val = ws.cell(row_num, 4).value
        print(f"Row {row_num}: {date_val} | {credit_val} | {str(desc_val)[:60]}")
        sample_count += 1
        if sample_count >= 10:
            break
