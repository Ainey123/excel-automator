import os
import csv
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# 1. Extract Received Invoices from FAST ENGINEERING MAR - 26.csv
register_file = os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv")
received_invoices = set()

if os.path.exists(register_file):
    with open(register_file, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        for row in reader:
            for cell in row:
                cell_upper = cell.strip().upper()
                # Assuming invoices start with FES-
                if "FES-" in cell_upper:
                    # In case multiple invoices are in one cell, split by newline or space if needed, 
                    # but usually it's comma separated or just the invoice
                    parts = cell_upper.replace('\n', ' ').replace(',', ' ').split()
                    for p in parts:
                        if "FES-" in p:
                            received_invoices.add(p.strip())

# 2. Add invoices explicitly matched from the Bank Statement PDF (April 18 - May 12)
bank_statement_invoices = [
    "FES-BAL-1368", # 81,461.35 on 21-Apr
    "FES-BAL-982",  # 70,223.00 on 22-Apr
    "FES-BAL-1366", # 439,329.03 on 24-Apr
    "FES-BAL-1148", # 74,572.09 on 28-Apr
    "FES-BAL-1351", # 558,951.23 on 07-May
    "FES-BAL-880"   # 148,399.53 on 11-May
]
for inv in bank_statement_invoices:
    received_invoices.add(inv)

# 3. Read Detailed PO register to map PO -> Invoice
detailed_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
po_to_inv = {}
if os.path.exists(detailed_register):
    with open(detailed_register, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        d_rows = list(reader)
    for r in d_rows[3:]:
        if len(r) > 3:
            inv = r[2].strip().upper()
            po = r[3].strip()
            if inv and po and po.lower() != "n/a" and po != "(blank)":
                po_to_inv[po] = inv

# 4. Process the Monthly CSVs
sheets_info = [
    {
        'filename': 'Customer Complaints & Payment Status 2026 jan.csv',
        'name': 'January (Regular)',
        'header_idx': 0
    },
    {
        'filename': 'Customer_Complaints___Payment_Status_2026freshJanuary.csv',
        'name': 'January (Fresh)',
        'header_idx': 0
    },
    {
        'filename': 'Customer Complaints & Payment Status 2026 feb.csv',
        'name': 'February',
        'header_idx': 0
    },
    {
        'filename': 'Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv',
        'name': 'March',
        'header_idx': 12
    }
]

report_output = []

for s in sheets_info:
    filepath = os.path.join(base_dir, s['filename'])
    if not os.path.exists(filepath):
        continue
        
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        rows = list(reader)
        
    header = [c.replace('\ufeff', '') for c in rows[s['header_idx']]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}
    
    inv_idx = col_map.get('INVOICE #', -1)
    po_idx = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)
    q_amt_idx = col_map.get('QUOTATION AMOUNT', -1)
    branch_idx = col_map.get('BRANCH', -1)
    client_idx = col_map.get('CLIENT NAME', -1)
    
    last_sr = None
    for r_idx, row in enumerate(rows[s['header_idx']+1:]):
        sr_val = row[0].strip() if len(row) > 0 else ""
        if not sr_val and last_sr:
            # End of table check
            if r_idx < len(rows) - s['header_idx'] - 1:
                next_row = rows[s['header_idx'] + r_idx + 2]
                next_sr = next_row[0].strip() if next_row else ""
                if not next_sr and "total" in " ".join(row).lower():
                    break
            else:
                break
        if sr_val:
            last_sr = sr_val
            
        if not last_sr or last_sr.upper() == 'SR #' or 'TOTAL' in last_sr.upper():
            continue
            
        inv_no = row[inv_idx].strip() if inv_idx < len(row) else ""
        po_no = row[po_idx].strip() if po_idx < len(row) else ""
        status = row[status_idx].strip() if status_idx < len(row) else ""
        branch = row[branch_idx].strip() if branch_idx < len(row) else ""
        client = row[client_idx].strip() if client_idx < len(row) else ""
        q_amt = row[q_amt_idx].strip() if q_amt_idx < len(row) else ""
        
        is_received = False
        source_note = ""
        matched_inv = ""
        
        # Check Invoice field against extracted received_invoices
        if inv_no and inv_no.lower() != "n/a" and inv_no.lower() != "pending":
            inv_key = inv_no.upper().strip().replace("FES-BAL-", "FES-BAL-").replace("FES-BAl-", "FES-BAL-")
            if inv_key in received_invoices:
                is_received = True
                matched_inv = inv_key
                if inv_key in bank_statement_invoices:
                    source_note = f"Found in Bank Statement PDF ({inv_key})"
                else:
                    source_note = f"Found in FAST ENGINEERING MAR - 26.csv ({inv_key})"
            else:
                # Handle cases like FES-BAL-1232-1232A which might map to individual invoices
                for part in inv_key.split('-'):
                    if part.isdigit():
                        test_inv = f"FES-BAL-{part}"
                        if test_inv in received_invoices:
                            is_received = True
                            matched_inv = test_inv
                            source_note = f"Found in FAST ENGINEERING MAR - 26.csv ({test_inv})"
                            break

        # Check PO mapping if invoice wasn't a direct match
        if not is_received and po_no and po_no.lower() != "n/a" and po_no.lower() != "pending":
            po_key = po_no.strip()
            if po_key in po_to_inv:
                inv_key = po_to_inv[po_key]
                if inv_key in received_invoices:
                    is_received = True
                    matched_inv = inv_key
                    source_note = f"PO {po_no} matches {inv_key} found in Payment Register/Bank Statement"

        # Also preserve already marked 'RECEIVED' rows in the CSV just in case
        if not is_received and ('RECEIVED' in status.upper() or 'RECEVIED' in status.upper()):
            is_received = True
            source_note = f"Already marked as Received in {s['name']} Sheet"
            
        final_status = "RECEIVED" if is_received else "PENDING"
        
        # Make note clear for Pending
        note = source_note if is_received else f"Not found in Register/Bank Statement (CSV says: {status})"

        report_output.append([
            s['name'],
            last_sr,
            client if client else "N/A",
            branch if branch else "N/A",
            inv_no if inv_no else "N/A",
            q_amt if q_amt else "N/A",
            final_status,
            note
        ])

# Write output to CSV
csv_report_path = os.path.join(base_dir, "payment_reconciliation_summary_v2.csv")
with open(csv_report_path, 'w', newline='', encoding='utf-8') as f:
    writer = csv.writer(f)
    writer.writerow([
        "Month (Sheet)", 
        "SR #", 
        "Client Name", 
        "Branch Name", 
        "Invoice #", 
        "Quotation Amount", 
        "Final Payment Status", 
        "Reconciliation Details"
    ])
    writer.writerows(report_output)

print(f"Updated CSV report generated at: {csv_report_path}")
