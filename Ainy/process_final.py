import pdfplumber
import pandas as pd
import re
import sys
from openpyxl import load_workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from copy import copy

sys.stdout.reconfigure(encoding='utf-8')

# ============================================================
# STEP 1: Parse PDF Bank Statement (Credits Only)
# ============================================================
file_pdf = "00761007345220_05192026103014.pdf"
date_pattern = re.compile(r'^\d{2}-\d{2}-\d{4}')

transactions = []
current_txn = None
previous_balance = None

print("Parsing PDF bank statement...")
with pdfplumber.open(file_pdf) as pdf:
    for page in pdf.pages:
        text = page.extract_text()
        if not text: continue
        
        lines = text.split('\n')
        for line in lines:
            line = line.strip()
            if not line: continue
            
            if "Opening Balance" in line and previous_balance is None:
                parts = line.split()
                try:
                    previous_balance = float(parts[-1].replace(',', ''))
                except:
                    pass
                continue
                
            if date_pattern.match(line):
                if current_txn:
                    current_txn['Description'] = " ".join(current_txn['Description_lines'])
                    if current_txn['Credit'] > 0:
                        transactions.append(current_txn)
                
                parts = line.split()
                date_val = parts[0]
                
                row_balance = None
                try:
                    row_balance = float(parts[-1].replace(',', ''))
                except:
                    pass
                
                credit = 0.0
                if row_balance is not None and previous_balance is not None:
                    diff = round(row_balance - previous_balance, 2)
                    if diff > 0:
                        credit = diff
                    previous_balance = row_balance
                elif row_balance is not None:
                    previous_balance = row_balance
                
                current_txn = {
                    'Date': date_val,
                    'Description_lines': [" ".join(parts[1:-2]) if len(parts) > 2 else ""],
                    'Cheq/Inst#': '',
                    'Credit': credit
                }
            elif current_txn is not None:
                if "Statement Of Account" in line or "From Date:" in line or "Page " in line or "Date Description" in line:
                    continue
                current_txn['Description_lines'].append(line)

if current_txn and current_txn['Credit'] > 0:
    current_txn['Description'] = " ".join(current_txn['Description_lines'])
    transactions.append(current_txn)

credits_df = pd.DataFrame(transactions)
credits_df = credits_df[['Date', 'Description', 'Cheq/Inst#', 'Credit']]
print(f"Found {len(credits_df)} credit transactions.")

# ============================================================
# STEP 2: Parse FAST ENGINEERING MAR - 26 (3)
# ============================================================
file_fast = "FAST ENGINEERING MAR - 26 (3).xlsb"
df_fast = pd.read_excel(file_fast, engine='pyxlsb', header=1)
df_fast.columns = [str(c).strip() for c in df_fast.columns]

# Build mapping: Net Payment Amount -> list of invoice info dicts
amount_to_invoices = {}
current_invoices = []

# Also build a master invoice lookup: invoice_no -> {amount, net_pay, wht, whst}
invoice_lookup = {}

for i, row in df_fast.iterrows():
    pay_no = row.get('Payment No')
    inv_no = row.get('Invoice Number')
    net_pay = row.get('Sum of Net Payment')
    inv_amt = row.get('Sum of Invoice Amount')
    wht = row.get('Sum of WHT')
    whst = row.get('Sum of WHST')
    
    if pd.isnull(net_pay):
        continue
        
    net_pay = round(float(net_pay), 2)
    
    if pd.notnull(pay_no) and 'Total' in str(pay_no):
        if current_invoices:
            if net_pay not in amount_to_invoices:
                amount_to_invoices[net_pay] = []
            amount_to_invoices[net_pay].append(", ".join(current_invoices))
        current_invoices = []
        continue
    
    if pd.notnull(pay_no) and 'Grand' in str(pay_no):
        continue
        
    if pd.notnull(inv_no) and str(inv_no).strip() != '' and str(inv_no).strip() != '(blank)':
        inv_str = str(inv_no).strip()
        current_invoices.append(inv_str)
        
        if net_pay not in amount_to_invoices:
            amount_to_invoices[net_pay] = []
        amount_to_invoices[net_pay].append(inv_str)
        
        # Store in lookup
        invoice_lookup[inv_str] = {
            'net_pay': net_pay,
            'inv_amt': float(inv_amt) if pd.notnull(inv_amt) else 0,
            'wht': float(wht) if pd.notnull(wht) else 0,
            'whst': float(whst) if pd.notnull(whst) else 0,
        }

print(f"Parsed {len(invoice_lookup)} invoices from FAST ENG file.")

# ============================================================
# STEP 3: Match credits with FAST ENG
# ============================================================
credits_df['Statement'] = ''
adjusted_rows = []
unadjusted_rows = []

for i, row in credits_df.iterrows():
    credit_amt = round(float(row['Credit']), 2)
    
    if credit_amt in amount_to_invoices and len(amount_to_invoices[credit_amt]) > 0:
        invs = amount_to_invoices[credit_amt].pop(0)
        stmt = f"Adjusted {credit_amt:,.2f} - Invoices: {invs}"
        credits_df.at[i, 'Statement'] = stmt
        adjusted_rows.append({'Date': row['Date'], 'Credit': credit_amt, 'Invoices': invs})
    else:
        unadjusted_rows.append({'Date': row['Date'], 'Credit': credit_amt, 'Description': row['Description'][:60]})

adjusted_amount = sum(r['Credit'] for r in adjusted_rows)
left_amount = sum(r['Credit'] for r in unadjusted_rows)

print(f"\nAdjusted: {adjusted_amount:,.2f} | Left: {left_amount:,.2f}")

# ============================================================
# STEP 4: Write Updated Excel with Summary at the End
# ============================================================
output_file = "00761007345220_05192026103014_Updated.xlsx"

wb = load_workbook(output_file) if False else None  # fresh workbook
from openpyxl import Workbook
wb = Workbook()
ws = wb.active
ws.title = "Credits"

# Styles
header_font = Font(bold=True, color="FFFFFF", size=12)
header_fill = PatternFill(start_color="2F5496", end_color="2F5496", fill_type="solid")
adjusted_fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
unadjusted_fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
summary_header_fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
summary_header_font = Font(bold=True, color="FFFFFF", size=13)
summary_fill_green = PatternFill(start_color="E2EFDA", end_color="E2EFDA", fill_type="solid")
summary_fill_red = PatternFill(start_color="FCE4EC", end_color="FCE4EC", fill_type="solid")
bold_font = Font(bold=True, size=11)
normal_font = Font(size=11)
thin_border = Border(
    left=Side(style='thin'), right=Side(style='thin'),
    top=Side(style='thin'), bottom=Side(style='thin')
)

# Write headers
headers = ['Date', 'Description', 'Cheq/Inst#', 'Credit', 'Statement']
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
    ws.cell(row=r, column=3, value=row['Cheq/Inst#'] if pd.notnull(row['Cheq/Inst#']) else '').border = thin_border
    
    credit_cell = ws.cell(row=r, column=4, value=row['Credit'])
    credit_cell.number_format = '#,##0.00'
    credit_cell.border = thin_border
    
    stmt_val = row['Statement'] if pd.notnull(row['Statement']) and row['Statement'] != '' else ''
    stmt_cell = ws.cell(row=r, column=5, value=stmt_val)
    stmt_cell.border = thin_border
    
    if stmt_val:
        for c in range(1, 6):
            ws.cell(row=r, column=c).fill = adjusted_fill
    else:
        for c in range(1, 6):
            ws.cell(row=r, column=c).fill = unadjusted_fill

# Column widths
ws.column_dimensions['A'].width = 14
ws.column_dimensions['B'].width = 65
ws.column_dimensions['C'].width = 15
ws.column_dimensions['D'].width = 18
ws.column_dimensions['E'].width = 55

# ============================================================
# STEP 5: Add Summary Section at the End
# ============================================================
summary_start = len(credits_df) + 4

# Summary Title
ws.merge_cells(start_row=summary_start, start_column=1, end_row=summary_start, end_column=5)
title_cell = ws.cell(row=summary_start, column=1, value="RECONCILIATION SUMMARY - FAST ENGINEERING MAR 2026")
title_cell.font = Font(bold=True, color="FFFFFF", size=14)
title_cell.fill = PatternFill(start_color="1F3864", end_color="1F3864", fill_type="solid")
title_cell.alignment = Alignment(horizontal='center', vertical='center')

# Summary stats
r = summary_start + 2
ws.cell(row=r, column=1, value="Total Credit Transactions:").font = bold_font
ws.cell(row=r, column=3, value=len(credits_df)).font = bold_font

r += 1
ws.cell(row=r, column=1, value="Total Credit Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=adjusted_amount + left_amount)
c.font = bold_font
c.number_format = '#,##0.00'

r += 2
# Adjusted section
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
adj_title = ws.cell(row=r, column=1, value="ADJUSTED AMOUNTS (Matched with FAST ENGINEERING)")
adj_title.font = summary_header_font
adj_title.fill = PatternFill(start_color="548235", end_color="548235", fill_type="solid")
adj_title.alignment = Alignment(horizontal='center')

r += 1
ws.cell(row=r, column=1, value="Total Adjusted Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=adjusted_amount)
c.font = Font(bold=True, size=12, color="006100")
c.number_format = '#,##0.00'
ws.cell(row=r, column=1).fill = summary_fill_green
ws.cell(row=r, column=2).fill = summary_fill_green
ws.cell(row=r, column=3).fill = summary_fill_green

r += 1
ws.cell(row=r, column=1, value="Number of Adjusted Transactions:").font = bold_font
ws.cell(row=r, column=3, value=len(adjusted_rows)).font = bold_font

r += 1
# Adjusted details header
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
    for c_idx in range(1, 4):
        ws.cell(row=r, column=c_idx).fill = summary_fill_green
    r += 1

r += 1
# Unadjusted section
ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=5)
unadj_title = ws.cell(row=r, column=1, value="UNADJUSTED AMOUNTS (Not Matched - Left Over)")
unadj_title.font = summary_header_font
unadj_title.fill = PatternFill(start_color="C00000", end_color="C00000", fill_type="solid")
unadj_title.alignment = Alignment(horizontal='center')

r += 1
ws.cell(row=r, column=1, value="Total Left Amount:").font = bold_font
c = ws.cell(row=r, column=3, value=left_amount)
c.font = Font(bold=True, size=12, color="9C0006")
c.number_format = '#,##0.00'
ws.cell(row=r, column=1).fill = summary_fill_red
ws.cell(row=r, column=2).fill = summary_fill_red
ws.cell(row=r, column=3).fill = summary_fill_red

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
    for c_idx in range(1, 4):
        ws.cell(row=r, column=c_idx).fill = summary_fill_red
    r += 1

wb.save(output_file)
print(f"\nSaved updated Excel with summary: {output_file}")

# ============================================================
# STEP 6: Update ainy_updated_6 Excel 
# ============================================================
ainy_file = "Customer_Complaints___Payment_Status_2026_ainy_updated_6.xlsx"
wb_ainy = load_workbook(ainy_file)

# Build set of adjusted invoices from FAST ENG
adjusted_invoice_set = set()
for adj in adjusted_rows:
    for inv in adj['Invoices'].split(', '):
        inv = inv.strip()
        adjusted_invoice_set.add(inv)

print(f"\nAdjusted invoices to update in ainy: {adjusted_invoice_set}")

# Update across all monthly sheets
sheets_to_check = ['Jan 2026', 'Feb 2026', 'Mar 2026', 'April 2026', 'May 2026']
updated_count = 0

for sheet_name in sheets_to_check:
    if sheet_name not in wb_ainy.sheetnames:
        continue
    ws_ainy = wb_ainy[sheet_name]
    
    # Find INVOICE # column and PAYMENT STATUS column and NET AMOUNT column
    header_row = 1
    inv_col = None
    status_col = None
    net_col = None
    inv_amt_col = None
    
    for col in range(1, ws_ainy.max_column + 1):
        val = ws_ainy.cell(row=header_row, column=col).value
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
        
    print(f"  {sheet_name}: INVOICE# col={inv_col}, STATUS col={status_col}, NET AMOUNT col={net_col}")
    
    for row in range(2, ws_ainy.max_row + 1):
        cell_val = ws_ainy.cell(row=row, column=inv_col).value
        if cell_val is None:
            continue
        
        inv_str = str(cell_val).strip()
        
        # Check for exact match or partial match
        matched_inv = None
        if inv_str in adjusted_invoice_set:
            matched_inv = inv_str
        else:
            # Handle combined invoice numbers like FES-BAL-1232-1232A
            for adj_inv in adjusted_invoice_set:
                if adj_inv in inv_str or inv_str in adj_inv:
                    matched_inv = adj_inv
                    break
        
        if matched_inv:
            # Update PAYMENT STATUS
            if status_col:
                ws_ainy.cell(row=row, column=status_col).value = "RECEIVED"
                ws_ainy.cell(row=row, column=status_col).fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
                ws_ainy.cell(row=row, column=status_col).font = Font(bold=True, color="006100")
            
            # Update NET AMOUNT from FAST ENG lookup
            if net_col and matched_inv in invoice_lookup:
                net_pay_val = invoice_lookup[matched_inv]['net_pay']
                ws_ainy.cell(row=row, column=net_col).value = net_pay_val
                ws_ainy.cell(row=row, column=net_col).number_format = '#,##0.00'
                ws_ainy.cell(row=row, column=net_col).fill = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
            
            updated_count += 1
            print(f"    Updated row {row}: {inv_str} -> RECEIVED (Net: {invoice_lookup.get(matched_inv, {}).get('net_pay', 'N/A')})")

wb_ainy.save(ainy_file)
print(f"\nUpdated {updated_count} invoice rows in {ainy_file}")
print("DONE!")
