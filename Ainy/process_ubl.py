import pdfplumber
import pandas as pd
import re
import sys
from openpyxl import load_workbook, Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# STEP 1: Parse UBL PDF Bank Statement (Credits Only)
# ============================================================
file_pdf = "UBL-22-May-2026 13_25_02.pdf"
date_pattern = re.compile(r'^\d{2}-\w{3}-\d{4}')
inv_pattern = re.compile(r'FES-UBL-\d+[A-Za-z]*', re.IGNORECASE)

transactions = []
current_txn = None

print("Parsing UBL PDF bank statement...")
with pdfplumber.open(file_pdf) as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        if not text:
            continue
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Skip headers/footers
            if any(skip in line for skip in [
                'Account Statement', 'Printed on', 'Account Number:',
                'Fast Engineering', 'House No', 'Near Lda', 'Lahore',
                'Balance:', 'As of:', 'Account type:', 'Currency:',
                'Reg. Cell', 'IBAN No:', 'CIF:', 'Branch:', 'Branch Code:',
                'Activity Summary', 'DATE PARTICULARS', 'For latest schedule',
                'UBL website', '111-825-888', 'UBLUnitedBankLtd',
                'www.ubldigital'
            ]):
                continue
            
            if date_pattern.match(line):
                # Save previous credit transaction
                if current_txn and current_txn['Credit'] > 0:
                    current_txn['Description'] = " ".join(current_txn['desc_lines'])
                    transactions.append(current_txn)
                elif current_txn:
                    pass
                
                parts = line.split()
                date_val = parts[0]
                
                # Extract numbers from end: balance, credit, debit
                remaining = parts[1:]
                num_tokens = []
                for p in reversed(remaining):
                    clean = p.replace(',', '')
                    try:
                        float(clean)
                        num_tokens.insert(0, p)
                    except:
                        break
                
                n_nums = len(num_tokens)
                desc_tokens = remaining[:-n_nums] if n_nums > 0 else remaining
                
                credit = 0.0
                if n_nums >= 3:
                    credit = float(num_tokens[-2].replace(',', ''))
                elif n_nums == 2:
                    credit = float(num_tokens[-2].replace(',', ''))
                
                current_txn = {
                    'Date': date_val,
                    'desc_lines': [" ".join(desc_tokens)],
                    'Credit': credit,
                }
                
            elif current_txn is not None:
                if 'Opening Balance' in line:
                    current_txn = None
                    continue
                current_txn['desc_lines'].append(line)

if current_txn and current_txn['Credit'] > 0:
    current_txn['Description'] = " ".join(current_txn['desc_lines'])
    transactions.append(current_txn)

# Build DataFrame
credits_data = []
for t in transactions:
    desc = t.get('Description', " ".join(t['desc_lines']))
    found_invs = inv_pattern.findall(desc)
    credits_data.append({
        'Date': t['Date'],
        'Description': desc,
        'Credit': t['Credit'],
        'UBL_Invoices': ", ".join(found_invs) if found_invs else ""
    })

credits_df = pd.DataFrame(credits_data)
print(f"Found {len(credits_df)} credit transactions.\n")

# ============================================================
# STEP 2: Build Statement column using UBL invoice refs
# ============================================================
# Credits that have FES-UBL invoice refs are "adjusted" (identified)
# Credits without invoice refs are "unadjusted"
credits_df['Statement'] = ''
adjusted_rows = []
unadjusted_rows = []

# Collect all UBL invoice numbers for ainy matching
all_ubl_invoices = set()

for i, row in credits_df.iterrows():
    credit_amt = round(float(row['Credit']), 2)
    ubl_invs = row.get('UBL_Invoices', '')
    
    if ubl_invs:
        stmt = f"Adjusted {credit_amt:,.2f} - Invoices: {ubl_invs}"
        credits_df.at[i, 'Statement'] = stmt
        adjusted_rows.append({
            'Date': row['Date'],
            'Credit': credit_amt,
            'Invoices': ubl_invs,
            'Description': row['Description'][:80]
        })
        for inv in ubl_invs.split(', '):
            all_ubl_invoices.add(inv.strip())
    else:
        unadjusted_rows.append({
            'Date': row['Date'],
            'Credit': credit_amt,
            'Description': row['Description'][:80]
        })

adjusted_amount = sum(r['Credit'] for r in adjusted_rows)
left_amount = sum(r['Credit'] for r in unadjusted_rows)

print(f"--- MATCHING RESULTS ---")
print(f"Adjusted (with invoice refs): {adjusted_amount:,.2f} ({len(adjusted_rows)} transactions)")
print(f"Left (no invoice refs):       {left_amount:,.2f} ({len(unadjusted_rows)} transactions)")
print(f"\nAll UBL invoices found: {sorted(all_ubl_invoices)}")

for adj in adjusted_rows:
    print(f"  MATCHED: {adj['Date']} | {adj['Credit']:>15,.2f} | {adj['Invoices']}")

print(f"\nUnadjusted credits:")
for unadj in unadjusted_rows:
    print(f"  LEFT: {unadj['Date']} | {unadj['Credit']:>15,.2f} | {unadj['Description'][:60]}")

# ============================================================
# STEP 3: Write Updated Excel with Summary
# ============================================================
output_file = "UBL-22-May-2026_Updated.xlsx"

wb = Workbook()
ws = wb.active
ws.title = "UBL Credits"

# Styles
header_font = Font(bold=True, color="FFFFFF", size=12)
header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
adjusted_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
unadjusted_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
summary_fill_green = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
summary_fill_red = PatternFill(start_color="FCE4EC", end_color="FCE4EC", fill_type="solid")
bold_font = Font(bold=True, size=11)
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

# Write headers
headers = ['Date', 'Description', 'Credit', 'UBL Invoice Refs', 'Statement']
for col, h in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=h)
    cell.font = header_font
    cell.fill = header_fill
    cell.alignment = Alignment(horizontal='center', vertical='center')
    cell.border = thin_border

# Write data rows
for idx, row in credits_df.iterrows():
    r = idx + 2
    ws.cell(row=r, column=1, value=row['Date']).border = thin_border
    ws.cell(row=r, column=2, value=row['Description']).border = thin_border
    
    credit_cell = ws.cell(row=r, column=3, value=row['Credit'])
    credit_cell.number_format = '#,##0.00'
    credit_cell.border = thin_border
    
    ws.cell(row=r, column=4, value=row.get('UBL_Invoices', '')).border = thin_border
    
    stmt_val = row['Statement'] if pd.notnull(row['Statement']) and row['Statement'] != '' else ''
    ws.cell(row=r, column=5, value=stmt_val).border = thin_border
    
    fill = adjusted_fill if stmt_val else unadjusted_fill
    for c in range(1, 6):
        ws.cell(row=r, column=c).fill = fill

# Column widths
ws.column_dimensions['A'].width = 14
ws.column_dimensions['B'].width = 70
ws.column_dimensions['C'].width = 18
ws.column_dimensions['D'].width = 45
ws.column_dimensions['E'].width = 60

# ============================================================
# Summary Section
# ============================================================
summary_start = len(credits_df) + 4

ws.merge_cells(start_row=summary_start, start_column=1, end_row=summary_start, end_column=5)
title_cell = ws.cell(row=summary_start, column=1, value="RECONCILIATION SUMMARY - UBL BANK STATEMENT")
title_cell.font = Font(bold=True, color="FFFFFF", size=14)
title_cell.fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
title_cell.alignment = Alignment(horizontal='center', vertical='center')

r = summary_start + 2
ws.cell(row=r, column=1, value="Total Credit Transactions:").font = bold_font
ws.cell(row=r, column=3, value=len(credits_df)).font = bold_font

r += 1
ws.cell(row=r, column=1, value="Total Credit Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=adjusted_amount + left_amount)
c.font = bold_font
c.number_format = '#,##0.00'

# --- ADJUSTED ---
r += 2
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
adj_title = ws.cell(row=r, column=1, value="ADJUSTED AMOUNTS (With Invoice References)")
adj_title.font = Font(bold=True, color="FFFFFF", size=13)
adj_title.fill = PatternFill(start_color="548235", end_color="548235", fill_type="solid")
adj_title.alignment = Alignment(horizontal='center')

r += 1
ws.cell(row=r, column=1, value="Total Adjusted Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=adjusted_amount)
c.font = Font(bold=True, size=12, color="006100")
c.number_format = '#,##0.00'
for ci in range(1, 4):
    ws.cell(row=r, column=ci).fill = summary_fill_green

r += 1
ws.cell(row=r, column=1, value="Number of Adjusted Transactions:").font = bold_font
ws.cell(row=r, column=3, value=len(adjusted_rows)).font = bold_font

r += 1
for col, h in enumerate(['Date', 'Credit Amount', 'Invoice No(s)'], 1):
    cell = ws.cell(row=r, column=col, value=h)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="548235", end_color="548235", fill_type="solid")
    cell.border = thin_border

r += 1
for adj in adjusted_rows:
    ws.cell(row=r, column=1, value=adj['Date']).border = thin_border
    c = ws.cell(row=r, column=2, value=adj['Credit'])
    c.number_format = '#,##0.00'
    c.border = thin_border
    ws.cell(row=r, column=3, value=adj['Invoices']).border = thin_border
    for ci in range(1, 4):
        ws.cell(row=r, column=ci).fill = summary_fill_green
    r += 1

# --- UNADJUSTED ---
r += 1
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
unadj_title = ws.cell(row=r, column=1, value="UNADJUSTED AMOUNTS (No Invoice Reference - Left Over)")
unadj_title.font = Font(bold=True, color="FFFFFF", size=13)
unadj_title.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
unadj_title.alignment = Alignment(horizontal='center')

r += 1
ws.cell(row=r, column=1, value="Total Left Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=left_amount)
c.font = Font(bold=True, size=12, color="9C0006")
c.number_format = '#,##0.00'
for ci in range(1, 4):
    ws.cell(row=r, column=ci).fill = summary_fill_red

r += 1
ws.cell(row=r, column=1, value="Number of Unadjusted Transactions:").font = bold_font
ws.cell(row=r, column=3, value=len(unadjusted_rows)).font = bold_font

r += 1
for col, h in enumerate(['Date', 'Credit Amount', 'Description'], 1):
    cell = ws.cell(row=r, column=col, value=h)
    cell.font = Font(bold=True, color="FFFFFF")
    cell.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
    cell.border = thin_border

r += 1
for unadj in unadjusted_rows:
    ws.cell(row=r, column=1, value=unadj['Date']).border = thin_border
    c = ws.cell(row=r, column=2, value=unadj['Credit'])
    c.number_format = '#,##0.00'
    c.border = thin_border
    ws.cell(row=r, column=3, value=unadj['Description']).border = thin_border
    for ci in range(1, 4):
        ws.cell(row=r, column=ci).fill = summary_fill_red
    r += 1

wb.save(output_file)
print(f"\nSaved UBL updated Excel: {output_file}")

# ============================================================
# STEP 4: Update ainy_updated_6 with UBL invoice matches
# ============================================================
ainy_file = "Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx"
wb_ainy = load_workbook(ainy_file)

print(f"\nUBL invoices to search in ainy: {sorted(all_ubl_invoices)}")

# Build a lookup: UBL invoice -> credit amount from bank statement
ubl_inv_to_amount = {}
for adj in adjusted_rows:
    invs = adj['Invoices'].split(', ')
    # If multiple invoices share one credit, we can't split the amount
    # So store the total credit for reference
    for inv in invs:
        inv = inv.strip()
        ubl_inv_to_amount[inv] = adj['Credit']

sheets_to_check = ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']
updated_count = 0

for sheet_name in sheets_to_check:
    if sheet_name not in wb_ainy.sheetnames:
        continue
    ws_ainy = wb_ainy[sheet_name]
    
    inv_col = None
    status_col = None
    net_col = None
    inv_amt_col = None
    
    for col in range(1, ws_ainy.max_column + 1):
        val = ws_ainy.cell(row=1, column=col).value
        if val and 'INVOICE #' in str(val).upper():
            inv_col = col
        if val and 'PAYMENT STATUS' in str(val).upper():
            status_col = col
        if val and 'NET AMOUNT' in str(val).upper():
            net_col = col
        if val and 'INVOICE AMOUNT' in str(val).upper():
            inv_amt_col = col
    
    if inv_col is None:
        print(f"  {sheet_name}: No INVOICE # column found, skipping.")
        continue
    
    print(f"  {sheet_name}: INVOICE# col={inv_col}, STATUS col={status_col}, NET col={net_col}")
    
    for row_num in range(2, ws_ainy.max_row + 1):
        cell_val = ws_ainy.cell(row=row_num, column=inv_col).value
        if cell_val is None:
            continue
        
        inv_str = str(cell_val).strip()
        
        # Check if this invoice matches any UBL invoice from the bank statement
        matched_inv = None
        if inv_str in all_ubl_invoices:
            matched_inv = inv_str
        else:
            for ubl_inv in all_ubl_invoices:
                if ubl_inv in inv_str or inv_str in ubl_inv:
                    matched_inv = ubl_inv
                    break
        
        if matched_inv:
            if status_col:
                ws_ainy.cell(row=row_num, column=status_col).value = "RECEIVED"
                ws_ainy.cell(row=row_num, column=status_col).fill = PatternFill(
                    start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                ws_ainy.cell(row=row_num, column=status_col).font = Font(bold=True, color="006100")
            
            updated_count += 1
            credit_amt = ubl_inv_to_amount.get(matched_inv, 'N/A')
            print(f"    Updated row {row_num}: {inv_str} -> RECEIVED (Bank Credit: {credit_amt})")

wb_ainy.save(ainy_file)
print(f"\nUpdated {updated_count} invoice rows in {ainy_file}")
print("\nDONE!")
