import os
import csv
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# Define bank credits
credits = [
    {'date': '21-04-2026', 'amount': 81461.35, 'desc': 'Ac Transfer Cr FundTransfer', 'invoice': 'FES-BAL-1368'},
    {'date': '22-04-2026', 'amount': 70223.00, 'desc': 'IBFT From CMS FINANCE PK80ALFH00760010', 'invoice': 'FES-BAL-982'},
    {'date': '24-04-2026', 'amount': 439329.03, 'desc': 'Ac Transfer Cr FundTransfer', 'invoice': 'FES-BAL-1366'},
    {'date': '28-04-2026', 'amount': 74572.09, 'desc': 'IBFT From BULK ALFH007600100734', 'invoice': 'FES-BAL-1148'},
    {'date': '07-05-2026', 'amount': 558951.23, 'desc': 'Ac Transfer Cr FundTransfer', 'invoice': 'FES-BAL-1351'},
    {'date': '11-05-2026', 'amount': 148399.53, 'desc': 'Ac Transfer Cr- Finance FINAL BILL', 'invoice': 'FES-BAL-880'}
]

# Define register invoices
register_invoices = {
    # Jan 2026 Received
    "FES-BAL-1146": {"date": "30-Jan-26", "amount": 50590.0, "net": 44218.0, "status": "Received"},
    "FES-BAL-1200": {"date": "30-Jan-26", "amount": 195885.0, "net": 171212.0, "status": "Received"},
    "FES-BAL-988": {"date": "30-Jan-26", "amount": 235300.0, "net": 205663.0, "status": "Received"},
    "FES-BAL-820": {"date": "30-Jan-26", "amount": 685377.0, "net": 599050.0, "status": "Received"},
    "FES-BAL-877": {"date": "01-Jan-26", "amount": 151100.0, "net": 132069.0, "status": "Received"},
    "FES-BAL-1232": {"date": "06-Mar-26", "amount": 73976.0, "net": 66772.0, "status": "Received"},
    "FES-BAL-1232-A": {"date": "06-Mar-26", "amount": 13055.0, "net": 9394.0, "status": "Received"},
    "FES-BAL-878": {"date": "01-Jan-26", "amount": 288950.0, "net": 252555.0, "status": "Received"},
    "FES-BAL-880": {"date": "11-May-26", "amount": 169685.0, "net": 148312.0, "status": "Received"}, # Matched to 11-May bank credit
    "FES-BAL-881": {"date": "01-Jan-26", "amount": 390415.0, "net": 341240.0, "status": "Received"},

    # Feb 2026 Received
    "FES-BAL-1227": {"date": "13-Feb-26", "amount": 136900.0, "net": 119657.0, "status": "Received"},
    "FES-BAL-1195": {"date": "27-Feb-26", "amount": 26800.0, "net": 23425.0, "status": "Received"},
    "FES-BAL-1197": {"date": "27-Feb-26", "amount": 51460.0, "net": 44979.0, "status": "Received"},
    "FES-BAL-1004": {"date": "10-Feb-26", "amount": 48500.0, "net": 42391.0, "status": "Received"},
    "FES-BAL-981": {"date": "10-Feb-26", "amount": 463280.0, "net": 329887.0, "status": "Received"},
    "FES-BAL-982": {"date": "22-Apr-26", "amount": 99500.0, "net": 70851.0, "status": "Received"}, # Matched to 22-Apr bank credit
    "FES-BAL-1005": {"date": "10-Feb-26", "amount": 131750.0, "net": 115156.0, "status": "Received"},
    "FES-BAL-1140": {"date": "27-Feb-26", "amount": 6000.0, "net": 5244.0, "status": "Received"},
    "FES-BAL-1148": {"date": "28-Apr-26", "amount": 86580.0, "net": 75675.0, "status": "Received"}, # Matched to 28-Apr bank credit
    "FES-BAL-1175": {"date": "27-Feb-26", "amount": 213900.0, "net": 186958.0, "status": "Received"},
    "FES-BAL-1184": {"date": "27-Feb-26", "amount": 265000.0, "net": 231622.0, "status": "Received"},
    "FES-BAL-1185": {"date": "27-Feb-26", "amount": 98000.0, "net": 85656.0, "status": "Received"},
    "FES-BAL-1196": {"date": "27-Feb-26", "amount": 9200.0, "net": 8041.0, "status": "Received"},
    "FES-BAL-1165": {"date": "13-Feb-26", "amount": 153825.0, "net": 134450.0, "status": "Received"},
    "FES-BAL-1191": {"date": "13-Feb-26", "amount": 117530.0, "net": 102726.0, "status": "Received"},
    "FES-BAL-1192": {"date": "13-Feb-26", "amount": 716200.0, "net": 625990.0, "status": "Received"},
    "FES-BAL-1223": {"date": "13-Feb-26", "amount": 40800.0, "net": 35661.0, "status": "Received"},

    # March 2026 Received
    "FES-BAL-1304": {"date": "19-Mar-26", "amount": 18000.0, "net": 15733.0, "status": "Received"},
    "FES-BAL-1228": {"date": "19-Mar-26", "amount": 140000.0, "net": 122366.0, "status": "Received"},
    "FES-BAL-1233": {"date": "19-Mar-26", "amount": 115000.0, "net": 100515.0, "status": "Received"},
    "FES-BAL-1334": {"date": "19-Mar-26", "amount": 9000.0, "net": 7866.0, "status": "Received"},
    "FES-BAL-1335": {"date": "19-Mar-26", "amount": 260000.0, "net": 227251.0, "status": "Received"},
    "FES-BAL-1351": {"date": "07-May-26", "amount": 563079.0, "net": 558951.23, "status": "Received"}, # Matched to 07-May bank credit
    "FES-BAL-1366": {"date": "24-Apr-26", "amount": 488860.0, "net": 439329.03, "status": "Received"}, # Matched to 24-Apr bank credit
    "FES-BAL-1368": {"date": "21-Apr-26", "amount": 81500.0, "net": 81461.35, "status": "Received"} # Matched to 21-Apr bank credit
}

# PO mapping from detailed register
register_detailed = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
po_to_inv = {}
if os.path.exists(register_detailed):
    with open(register_detailed, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        d_rows = list(reader)
    for r in d_rows[3:]:
        if len(r) > 3:
            inv = r[2].strip().upper()
            po = r[3].strip()
            if inv and po and po.lower() != "n/a" and po != "(blank)":
                po_to_inv[po] = inv

# Monthly sheet paths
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

def clean_amount(val_str):
    if not val_str:
        return 0.0
    val_clean = val_str.replace(",", "").replace("(", "").replace(")", "").strip()
    try:
        return float(val_clean)
    except ValueError:
        return 0.0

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
    
    received_list = []
    pending_list = []
    
    last_sr = None
    for r_idx, row in enumerate(rows[s['header_idx']+1:]):
        sr_val = row[0].strip() if len(row) > 0 else ""
        if not sr_val and last_sr:
            # Check if indeed end of table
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
        
        # 1. Check Invoice field
        if inv_no and inv_no.lower() != "n/a" and inv_no.lower() != "pending":
            inv_key = inv_no.upper().strip()
            # Normalize common misspelling
            inv_key = inv_key.replace("FES-BAl-", "FES-BAL-")
            if inv_key in register_invoices:
                is_received = True
                matched_inv = inv_key
                info = register_invoices[inv_key]
                source_note = f"Invoice {inv_key} received on {info['date']} (Net: {info['net']:,.2f})"
        
        # 2. Check PO field
        if not is_received and po_no and po_no.lower() != "n/a" and po_no.lower() != "pending":
            po_key = po_no.strip()
            if po_key in po_to_inv:
                inv_key = po_to_inv[po_key]
                if inv_key in register_invoices:
                    is_received = True
                    matched_inv = inv_key
                    info = register_invoices[inv_key]
                    source_note = f"PO {po_no} matches Invoice {inv_key} received on {info['date']} (Net: {info['net']:,.2f})"
        
        # 3. Check if sheet status is already Received
        if not is_received and ('RECEIVED' in status.upper() or 'RECEVIED' in status.upper()):
            is_received = True
            source_note = f"Already marked as Received in Sheet"
            
        row_info = {
            'sr': last_sr,
            'branch': branch,
            'client': client,
            'invoice': inv_no if inv_no else "N/A",
            'po': po_no if po_no else "N/A",
            'amount': q_amt if q_amt else "N/A",
            'status': status if status else "N/A",
            'matched_inv': matched_inv if matched_inv else "N/A",
            'note': source_note if source_note else "No payment record found"
        }
        
        if is_received:
            received_list.append(row_info)
        else:
            pending_list.append(row_info)
            
    report_output.append({
        'sheet': s['name'],
        'received': received_list,
        'pending': pending_list
    })

# Write to markdown file
report_path = os.path.join(base_dir, "payment_reconciliation_summary.md")
with open(report_path, 'w', encoding='utf-8') as f:
    f.write("# Payment Reconciliation Summary Report\n\n")
    f.write("> **Sources:** Bank Statement PDF (Credits from April 18 to May 12, 2026), March Payment Register, Monthly Audit Sheets\n\n")
    
    f.write("## Bank Statement Credits Matched to Invoices\n")
    f.write("| Bank Credit Date | Bank Credit Amount | Description | Matched Invoice | Status |\n")
    f.write("| --- | --- | --- | --- | --- |\n")
    for cred in credits:
        f.write(f"| {cred['date']} | {cred['amount']:,.2f} | {cred['desc']} | `{cred['invoice']}` | **Received** |\n")
    f.write("\n---\n\n")
    
    for r in report_output:
        f.write(f"## Sheet: {r['sheet']}\n")
        f.write(f"- **Received (Paid) count:** {len(r['received'])}\n")
        f.write(f"- **Pending count:** {len(r['pending'])}\n\n")
        
        f.write("### 🟢 RECEIVED (PAID) ROWS\n")
        if r['received']:
            f.write("| SR # | Client | Branch Name | Invoice # | Amount | Reconciliation Source / Payment Date |\n")
            f.write("| --- | --- | --- | --- | --- | --- |\n")
            for row in r['received']:
                f.write(f"| {row['sr']} | {row['client']} | {row['branch']} | `{row['invoice']}` | {row['amount']} | {row['note']} |\n")
        else:
            f.write("*None*\n")
            
        f.write("\n### 🔴 PENDING ROWS\n")
        if r['pending']:
            f.write("| SR # | Client | Branch Name | Invoice # | Amount | Current Status |\n")
            f.write("| --- | --- | --- | --- | --- | --- |\n")
            for row in r['pending']:
                f.write(f"| {row['sr']} | {row['client']} | {row['branch']} | `{row['invoice']}` | {row['amount']} | {row['status']} |\n")
        else:
            f.write("*None*\n")
            
        f.write("\n---\n\n")

print(f"Markdown report generated at: {report_path}")
