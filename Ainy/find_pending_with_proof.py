import os
import csv
import sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# ─────────────────────────────────────────────
# STEP 1: Read FAST ENGINEERING MAR - 26.csv with FULL row detail
# ─────────────────────────────────────────────
register_file = os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv")
received_invoices = {}

with open(register_file, 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.reader(f)
    reg_rows = list(reader)

# Header row (row 1): Payment No | Invoice Voucher | Operating Unit | Payment Date | Invoice Number | STAN_NO | Sum of Invoice Amount | Sum of WHST | Sum of WHT | Sum of Net Payment
current_pay_no    = ""
current_inv_vch   = ""

for row in reg_rows[2:]:
    if len(row) < 10:
        continue
    pay_no  = row[0].strip()
    inv_vch = row[1].strip()
    op_unit = row[2].strip()
    pay_date= row[3].strip()
    inv_no  = row[4].strip().upper()
    gross   = row[6].strip()
    whst    = row[7].strip()
    wht     = row[8].strip()
    net     = row[9].strip()

    if pay_no and "Total" not in pay_no and "Grand" not in pay_no:
        current_pay_no = pay_no
    if inv_vch:
        current_inv_vch = inv_vch

    if inv_no and inv_no.startswith("FES-") and pay_date and pay_date != "Payment Date":
        received_invoices[inv_no] = {
            "payment_no":  current_pay_no,
            "inv_voucher": current_inv_vch,
            "op_unit":     op_unit,
            "date":        pay_date,
            "gross":       gross,
            "whst":        whst,
            "wht":         wht,
            "net":         net,
            "source_file": "FAST ENGINEERING MAR - 26.csv",
        }

# ─────────────────────────────────────────────
# STEP 2: Read fast enigneering - pament register_files.csv (PO detail)
# ─────────────────────────────────────────────
detailed_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
po_to_inv  = {}
po_details = {}

with open(detailed_register, 'r', encoding='utf-8', errors='ignore') as f:
    reader = csv.reader(f)
    d_rows = list(reader)

# Try to detect header
det_header = [c.strip() for c in d_rows[0]] if d_rows else []
for r in d_rows[3:]:
    if len(r) < 4:
        continue
    inv  = r[2].strip().upper()
    po   = r[3].strip()
    if not po or po.lower() in ("n/a", "(blank)", "p.o number", ""):
        continue
    po_to_inv[po] = inv
    # Grab as much detail as possible
    po_details[po] = {
        "inv":         inv,
        "raw_row":     r[:12],
        "source_file": "fast enigneering - pament register_files.csv",
        "row_data":    ", ".join(r[:12])
    }
    # If this invoice has payment info, add to received_invoices
    pay_date = r[5].strip() if len(r) > 5 else ""
    gross    = r[6].strip() if len(r) > 6 else ""
    net      = r[9].strip() if len(r) > 9 else ""
    if inv and inv.startswith("FES-") and pay_date and pay_date not in ("Payment Date", ""):
        if inv not in received_invoices:
            received_invoices[inv] = {
                "payment_no":  "",
                "inv_voucher": "",
                "op_unit":     "",
                "date":        pay_date,
                "gross":       gross,
                "whst":        "",
                "wht":         "",
                "net":         net,
                "source_file": "fast enigneering - pament register_files.csv",
            }

# ─────────────────────────────────────────────
# STEP 3: Bank Statement PDF credits with EXACT transaction description
# ─────────────────────────────────────────────
bank_credits = {
    "FES-BAL-1368": {
        "bank_date":   "21-Apr-2026",
        "bank_amount": "81,461.35",
        "bank_desc":   "Ac Transfer Cr FundTransfer",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 21-Apr-2026",
    },
    "FES-BAL-982":  {
        "bank_date":   "22-Apr-2026",
        "bank_amount": "70,223.00",
        "bank_desc":   "IBFT From CMS FINANCE PK80ALFH00760010",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 22-Apr-2026",
    },
    "FES-BAL-1366": {
        "bank_date":   "24-Apr-2026",
        "bank_amount": "439,329.03",
        "bank_desc":   "Ac Transfer Cr FundTransfer",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 24-Apr-2026",
    },
    "FES-BAL-1148": {
        "bank_date":   "28-Apr-2026",
        "bank_amount": "74,572.09",
        "bank_desc":   "IBFT From BULK ALFH007600100734",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 28-Apr-2026",
    },
    "FES-BAL-1351": {
        "bank_date":   "07-May-2026",
        "bank_amount": "558,951.23",
        "bank_desc":   "Ac Transfer Cr FundTransfer",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 07-May-2026",
    },
    "FES-BAL-880":  {
        "bank_date":   "11-May-2026",
        "bank_amount": "148,399.53",
        "bank_desc":   "Ac Transfer Cr- Finance FINAL BILL",
        "bank_ref":    "Bank Statement PDF Page - Credit entry 11-May-2026",
    },
}

# ─────────────────────────────────────────────
# STEP 4: Process monthly sheets — only rows that are PENDING but actually RECEIVED
# ─────────────────────────────────────────────
sheets_info = [
    {'filename': 'Customer Complaints & Payment Status 2026 jan.csv',        'name': 'January (Regular)', 'header_idx': 0},
    {'filename': 'Customer_Complaints___Payment_Status_2026freshJanuary.csv','name': 'January (Fresh)',   'header_idx': 0},
    {'filename': 'Customer Complaints & Payment Status 2026 feb.csv',        'name': 'February',          'header_idx': 0},
    {'filename': 'Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv','name': 'March',       'header_idx': 12},
]

output_rows = []

for s in sheets_info:
    filepath = os.path.join(base_dir, s['filename'])
    if not os.path.exists(filepath):
        continue

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        rows = list(reader)

    header  = [c.replace('\ufeff', '').strip() for c in rows[s['header_idx']]]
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
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL','SUMMARY','COMPLETED:','PENDING:','PAYMENT AWAITING')):
            continue

        inv_no  = row_padded[inv_idx].strip()   if inv_idx  >= 0 and inv_idx  < len(row_padded) else ""
        po_no   = row_padded[po_idx].strip()    if po_idx   >= 0 and po_idx   < len(row_padded) else ""
        status  = row_padded[status_idx].strip() if status_idx >= 0 and status_idx < len(row_padded) else ""
        branch  = row_padded[branch_idx].strip() if branch_idx >= 0 and branch_idx < len(row_padded) else ""
        client  = row_padded[client_idx].strip() if client_idx >= 0 and client_idx < len(row_padded) else ""
        q_amt   = row_padded[q_amt_idx].strip()  if q_amt_idx  >= 0 and q_amt_idx  < len(row_padded) else ""
        inv_amt = row_padded[inv_amt_idx].strip() if inv_amt_idx >= 0 and inv_amt_idx < len(row_padded) else ""
        date_val= row_padded[date_idx].strip()   if date_idx   >= 0 and date_idx   < len(row_padded) else ""
        subject = row_padded[subject_idx].strip() if subject_idx >= 0 and subject_idx < len(row_padded) else ""

        # Skip already-received rows
        if status.upper() in ("RECEIVED", "RECEVIED"):
            continue

        # --- Check if actually received ---
        is_received = False
        matched_inv = ""
        how_matched = ""
        reg_info    = {}
        bank_info   = {}

        # Check invoice
        if inv_no and inv_no.upper() not in ("N/A", "PENDING", "RECEIVED", ""):
            inv_key = inv_no.upper().strip().replace("FES-BAl-", "FES-BAL-")
            if inv_key in received_invoices:
                is_received = True
                matched_inv = inv_key
                how_matched = "Invoice # match"
                reg_info    = received_invoices[inv_key]
            else:
                for part in inv_key.split("-"):
                    if part.isdigit():
                        test_key = "FES-BAL-" + part
                        if test_key in received_invoices:
                            is_received = True
                            matched_inv = test_key
                            how_matched = "Invoice # partial match (" + test_key + ")"
                            reg_info    = received_invoices[test_key]
                            break

        # Check PO
        if not is_received and po_no and po_no.upper() not in ("N/A", "PENDING", ""):
            mapped_inv = po_to_inv.get(po_no, "")
            if mapped_inv and mapped_inv in received_invoices:
                is_received = True
                matched_inv = mapped_inv
                how_matched = "PO# " + po_no + " → Invoice " + mapped_inv
                reg_info    = received_invoices[mapped_inv]

        if not is_received:
            continue

        # Get bank statement details if available
        if matched_inv in bank_credits:
            bank_info = bank_credits[matched_inv]

        # Build output row
        output_rows.append([
            # YOUR CSV INFO
            s['name'],
            last_sr,
            date_val,
            client,
            branch,
            subject[:80],
            inv_no if inv_no else "N/A",
            po_no  if po_no  else "N/A",
            q_amt  if q_amt  else inv_amt,
            status if status else "(blank)",

            # HOW IT WAS MATCHED
            how_matched,
            matched_inv,

            # REGISTER REFERENCE (FAST ENGINEERING MAR - 26.csv)
            reg_info.get("payment_no",  ""),
            reg_info.get("inv_voucher", ""),
            reg_info.get("op_unit",     ""),
            reg_info.get("date",        ""),
            reg_info.get("gross",       ""),
            reg_info.get("whst",        ""),
            reg_info.get("wht",         ""),
            reg_info.get("net",         ""),
            reg_info.get("source_file", ""),

            # BANK STATEMENT REFERENCE (PDF)
            bank_info.get("bank_date",   "N/A — not in bank statement"),
            bank_info.get("bank_amount", ""),
            bank_info.get("bank_desc",   ""),
            bank_info.get("bank_ref",    ""),
        ])

# ─────────────────────────────────────────────
# STEP 5: Write CSV
# ─────────────────────────────────────────────
out_path = os.path.join(base_dir, "PENDING_BUT_RECEIVED_WITH_PROOF.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        # YOUR CSV
        "MONTH (SHEET)", "SR # in CSV", "DATE in CSV", "CLIENT", "BRANCH",
        "TICKET / SUBJECT", "INVOICE # in CSV", "PO # in CSV", "AMOUNT", "CSV STATUS (WRONG)",
        # MATCH LOGIC
        "HOW IT WAS MATCHED", "MATCHED INVOICE #",
        # REGISTER PROOF
        "REGISTER: Payment No", "REGISTER: Invoice Voucher No",
        "REGISTER: Operating Unit", "REGISTER: Payment Date",
        "REGISTER: Gross Amount", "REGISTER: WHST Deducted",
        "REGISTER: WHT Deducted", "REGISTER: Net Amount Paid",
        "REGISTER: Source File",
        # BANK PROOF
        "BANK PDF: Credit Date", "BANK PDF: Credit Amount",
        "BANK PDF: Transaction Description", "BANK PDF: Reference",
    ])
    writer.writerows(output_rows)

print(f"File saved: {out_path}")
print(f"Total rows with full proof: {len(output_rows)}")
print()

# Print detailed proof for each row
print("=" * 100)
print("DETAILED PROOF FOR EACH ROW")
print("=" * 100)
for r in output_rows:
    print(f"\nSheet: {r[0]}  |  SR#: {r[1]}  |  Date: {r[2]}")
    print(f"  Branch:          {r[4]}")
    print(f"  Invoice in CSV:  {r[6]}    PO in CSV: {r[7]}")
    print(f"  CSV shows:       {r[9]}")
    print(f"  Matched by:      {r[10]}")
    print(f"  Matched Invoice: {r[11]}")
    print(f"  --- REGISTER PROOF (FAST ENGINEERING MAR - 26.csv) ---")
    print(f"  Payment No:      {r[12]}")
    print(f"  Invoice Voucher: {r[13]}")
    print(f"  Payment Date:    {r[15]}")
    print(f"  Gross:           {r[16]}    WHT: {r[18]}    Net Paid: {r[19]}")
    print(f"  Source:          {r[20]}")
    if r[21] != "N/A — not in bank statement":
        print(f"  --- BANK STATEMENT PDF PROOF ---")
        print(f"  Bank Credit Date:   {r[21]}")
        print(f"  Bank Credit Amount: {r[22]}")
        print(f"  Description:        {r[23]}")
