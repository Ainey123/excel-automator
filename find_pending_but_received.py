import os
import csv
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# ─────────────────────────────────────────────
# STEP 1: Extract ALL paid invoices from FAST ENGINEERING MAR - 26.csv
# ─────────────────────────────────────────────
register_file = os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv")
received_invoices = {}   # invoice_no -> {date, gross, net, payment_no}

with open(register_file, 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.reader(f)
    reg_rows = list(reader)

current_pay_no = ""
for row in reg_rows[2:]:
    if len(row) < 10:
        continue
    pay_no = row[0].strip()
    if pay_no and "Total" not in pay_no and "Grand" not in pay_no:
        current_pay_no = pay_no

    inv = row[4].strip().upper()
    date = row[3].strip()
    gross = row[6].strip()
    net = row[9].strip()

    if inv and inv.startswith("FES-") and date and date != "Payment Date":
        received_invoices[inv] = {
            "date": date,
            "gross": gross,
            "net": net,
            "payment_no": current_pay_no
        }

# ─────────────────────────────────────────────
# STEP 2: Extract from fast enigneering - pament register_files.csv (detailed)
# ─────────────────────────────────────────────
detailed_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
po_to_inv = {}
inv_to_detail = {}

with open(detailed_register, 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.reader(f)
    d_rows = list(reader)

for r in d_rows[3:]:
    if len(r) < 10:
        continue
    inv = r[2].strip().upper()
    po = r[3].strip()
    pay_date = r[5].strip() if len(r) > 5 else ""
    gross_val = r[6].strip() if len(r) > 6 else ""
    net_val = r[9].strip() if len(r) > 9 else ""

    if inv and po and po.lower() != "n/a" and po != "(blank)" and po:
        po_to_inv[po] = inv

    # Also add these to received_invoices if not already there
    if inv and inv.startswith("FES-") and pay_date and pay_date not in ("Payment Date", ""):
        if inv not in received_invoices:
            received_invoices[inv] = {
                "date": pay_date,
                "gross": gross_val,
                "net": net_val,
                "payment_no": ""
            }

# ─────────────────────────────────────────────
# STEP 3: Bank Statement PDF Credits
# ─────────────────────────────────────────────
bank_credits = {
    "FES-BAL-1368": {"date": "21-Apr-26", "gross": "81,500",   "net": "81,461.35",  "bank_credit": "81,461.35"},
    "FES-BAL-982":  {"date": "22-Apr-26", "gross": "99,500",   "net": "70,223.00",  "bank_credit": "70,223.00"},
    "FES-BAL-1366": {"date": "24-Apr-26", "gross": "488,860",  "net": "439,329.03", "bank_credit": "439,329.03"},
    "FES-BAL-1148": {"date": "28-Apr-26", "gross": "86,580",   "net": "74,572.09",  "bank_credit": "74,572.09"},
    "FES-BAL-1351": {"date": "07-May-26", "gross": "563,079",  "net": "558,951.23", "bank_credit": "558,951.23"},
    "FES-BAL-880":  {"date": "11-May-26", "gross": "169,685",  "net": "148,399.53", "bank_credit": "148,399.53"},
}
for inv, info in bank_credits.items():
    if inv not in received_invoices:
        received_invoices[inv] = {"date": info["date"], "gross": info["gross"], "net": info["net"], "payment_no": "Bank PDF"}
    else:
        received_invoices[inv]["bank_credit"] = info["bank_credit"]
        received_invoices[inv]["bank_date"] = info["date"]

# ─────────────────────────────────────────────
# STEP 4: Process monthly CSVs — find PENDING rows that are actually RECEIVED
# ─────────────────────────────────────────────
sheets_info = [
    {'filename': 'Customer Complaints & Payment Status 2026 jan.csv',
     'name': 'January (Regular)', 'header_idx': 0},
    {'filename': 'Customer_Complaints___Payment_Status_2026freshJanuary.csv',
     'name': 'January (Fresh)', 'header_idx': 0},
    {'filename': 'Customer Complaints & Payment Status 2026 feb.csv',
     'name': 'February', 'header_idx': 0},
    {'filename': 'Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv',
     'name': 'March', 'header_idx': 12},
]

correction_rows = []

for s in sheets_info:
    filepath = os.path.join(base_dir, s['filename'])
    if not os.path.exists(filepath):
        continue

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        rows = list(reader)

    header = [c.replace('\ufeff', '').strip() for c in rows[s['header_idx']]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}

    inv_idx    = col_map.get('INVOICE #', -1)
    po_idx     = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)
    q_amt_idx  = col_map.get('QUOTATION AMOUNT', -1)
    inv_amt_idx= col_map.get('INVOICE AMOUNT', -1)
    branch_idx = col_map.get('BRANCH', -1)
    client_idx = col_map.get('CLIENT NAME', -1)
    date_idx   = col_map.get('DATE', -1)
    subject_idx= col_map.get('TICKET # / SUBJECT', -1)

    last_sr = None
    for r_idx, row in enumerate(rows[s['header_idx'] + 1:]):
        row_padded = list(row) + [""] * max(0, len(header) - len(row))
        sr_val = row_padded[0].strip() if row_padded else ""
        if sr_val:
            last_sr = sr_val
        if not last_sr or last_sr.upper() in ('SR #', 'SR#') or 'TOTAL' in last_sr.upper():
            continue
        row_text = " ".join(row_padded).strip()
        if not row_text:
            continue
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL', 'SUMMARY', 'COMPLETED:', 'PENDING:', 'PAYMENT AWAITING')):
            continue

        inv_no  = row_padded[inv_idx].strip()  if inv_idx  >= 0 and inv_idx  < len(row_padded) else ""
        po_no   = row_padded[po_idx].strip()   if po_idx   >= 0 and po_idx   < len(row_padded) else ""
        status  = row_padded[status_idx].strip() if status_idx >= 0 and status_idx < len(row_padded) else ""
        branch  = row_padded[branch_idx].strip() if branch_idx >= 0 and branch_idx < len(row_padded) else ""
        client  = row_padded[client_idx].strip() if client_idx >= 0 and client_idx < len(row_padded) else ""
        q_amt   = row_padded[q_amt_idx].strip()  if q_amt_idx  >= 0 and q_amt_idx  < len(row_padded) else ""
        inv_amt = row_padded[inv_amt_idx].strip() if inv_amt_idx >= 0 and inv_amt_idx < len(row_padded) else ""
        date_val= row_padded[date_idx].strip()   if date_idx   >= 0 and date_idx   < len(row_padded) else ""
        subject = row_padded[subject_idx].strip() if subject_idx >= 0 and subject_idx < len(row_padded) else ""

        # Only process rows that are NOT already marked RECEIVED in the CSV
        csv_is_received = status.upper() in ("RECEIVED", "RECEVIED")
        if csv_is_received:
            continue  # Skip — already correct in CSV

        # Now check if this PENDING row is actually in the register/bank
        is_actually_received = False
        source = ""
        reg_date = ""
        reg_gross = ""
        reg_net = ""
        bank_credit = ""
        bank_date = ""
        matched_inv = ""

        # Check Invoice field
        if inv_no and inv_no.upper() not in ("N/A", "PENDING", "RECEIVED", ""):
            inv_key = inv_no.upper().strip().replace("FES-BAl-", "FES-BAL-")
            if inv_key in received_invoices:
                is_actually_received = True
                matched_inv = inv_key
                info = received_invoices[inv_key]
                reg_date  = info.get("date", "")
                reg_gross = info.get("gross", "")
                reg_net   = info.get("net", "")
                bank_credit = info.get("bank_credit", "")
                bank_date   = info.get("bank_date", "")
                if inv_key in bank_credits:
                    source = "Bank Statement PDF"
                else:
                    source = "FAST ENGINEERING Register"
            else:
                # Try partial e.g. FES-BAL-1232-1232A
                for part in inv_key.split("-"):
                    if part.isdigit():
                        test_key = "FES-BAL-" + part
                        if test_key in received_invoices:
                            is_actually_received = True
                            matched_inv = test_key
                            info = received_invoices[test_key]
                            reg_date  = info.get("date", "")
                            reg_gross = info.get("gross", "")
                            reg_net   = info.get("net", "")
                            bank_credit = info.get("bank_credit", "")
                            bank_date   = info.get("bank_date", "")
                            source = "FAST ENGINEERING Register (partial: " + test_key + ")"
                            break

        # Check PO number
        if not is_actually_received and po_no and po_no.upper() not in ("N/A", "PENDING", ""):
            mapped_inv = po_to_inv.get(po_no, "")
            if mapped_inv and mapped_inv in received_invoices:
                is_actually_received = True
                matched_inv = mapped_inv
                info = received_invoices[mapped_inv]
                reg_date  = info.get("date", "")
                reg_gross = info.get("gross", "")
                reg_net   = info.get("net", "")
                bank_credit = info.get("bank_credit", "")
                bank_date   = info.get("bank_date", "")
                source = "PO " + po_no + " → " + mapped_inv + " in Detailed Register"
                if mapped_inv in bank_credits:
                    source += " + Bank PDF"

        if is_actually_received:
            correction_rows.append([
                s['name'],          # Month Sheet
                last_sr,            # SR # in your CSV
                date_val,           # Date from CSV
                client,             # Client
                branch,             # Branch
                subject[:60] if subject else "",  # Ticket/Subject (truncated)
                inv_no if inv_no else "N/A",     # Invoice # in CSV
                po_no if po_no else "N/A",       # PO # in CSV
                q_amt if q_amt else inv_amt,     # Amount
                status if status else "Blank",   # What CSV currently shows
                "✅ RECEIVED",      # Correct status
                matched_inv,        # Matched Invoice in Register
                source,             # Source of confirmation
                reg_date,           # Payment date from register
                reg_gross,          # Gross from register
                reg_net,            # Net after tax
                bank_credit if bank_credit else "N/A",  # Bank credit received
                bank_date if bank_date else "N/A",      # Bank credit date
            ])

# ─────────────────────────────────────────────
# STEP 5: Write output
# ─────────────────────────────────────────────
out_path = os.path.join(base_dir, "PENDING_BUT_ACTUALLY_RECEIVED.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        "MONTH (SHEET)",
        "SR # (in your CSV)",
        "DATE",
        "CLIENT NAME",
        "BRANCH NAME",
        "TICKET / SUBJECT",
        "INVOICE # (in CSV)",
        "PO # (in CSV)",
        "AMOUNT",
        "CSV CURRENT STATUS ← WRONG",
        "CORRECT STATUS",
        "MATCHED INVOICE (in Register)",
        "CONFIRMED BY",
        "PAYMENT DATE (Register)",
        "GROSS AMOUNT (Register)",
        "NET AFTER TAX (Register)",
        "ACTUAL BANK CREDIT RECEIVED",
        "BANK CREDIT DATE",
    ])
    writer.writerows(correction_rows)

print(f"Done! File saved: {out_path}")
print(f"Total rows that show PENDING in CSV but are actually RECEIVED: {len(correction_rows)}")
print()
print("Breakdown by sheet:")
from collections import Counter
counts = Counter(r[0] for r in correction_rows)
for sheet, count in counts.items():
    print(f"  {sheet}: {count} rows need updating")
