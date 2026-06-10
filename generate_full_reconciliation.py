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
received_invoices = {}   # invoice_no -> {date, gross, net}

if os.path.exists(register_file):
    with open(register_file, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        reg_rows = list(reader)

    # Header is row index 1: Payment No | Invoice Voucher | Operating Unit | Payment Date | Invoice Number | ...
    # Invoice Number = col 4, Payment Date = col 3, Gross = col 6, Net = col 9
    for row in reg_rows[2:]:
        if len(row) < 10:
            continue
        inv = row[4].strip().upper()
        date = row[3].strip()
        gross = row[6].strip()
        net = row[9].strip()
        if inv and inv.startswith("FES-") and date:
            received_invoices[inv] = {"date": date, "gross": gross, "net": net}

# ─────────────────────────────────────────────
# STEP 2: Add Bank Statement PDF credits
# ─────────────────────────────────────────────
bank_credits = {
    "FES-BAL-1368": {"date": "21-Apr-26", "gross": "81,500",    "net": "81,461.35",   "desc": "Bank Statement Credit 21-Apr-2026"},
    "FES-BAL-982":  {"date": "22-Apr-26", "gross": "99,500",    "net": "70,223.00",   "desc": "Bank Statement Credit 22-Apr-2026"},
    "FES-BAL-1366": {"date": "24-Apr-26", "gross": "488,860",   "net": "439,329.03",  "desc": "Bank Statement Credit 24-Apr-2026"},
    "FES-BAL-1148": {"date": "28-Apr-26", "gross": "86,580",    "net": "74,572.09",   "desc": "Bank Statement Credit 28-Apr-2026"},
    "FES-BAL-1351": {"date": "07-May-26", "gross": "563,079",   "net": "558,951.23",  "desc": "Bank Statement Credit 07-May-2026"},
    "FES-BAL-880":  {"date": "11-May-26", "gross": "169,685",   "net": "148,399.53",  "desc": "Bank Statement Credit 11-May-2026"},
}

# Merge bank credits into received_invoices (bank statement takes priority on net)
for inv, info in bank_credits.items():
    if inv not in received_invoices:
        received_invoices[inv] = {"date": info["date"], "gross": info["gross"], "net": info["net"]}
    else:
        # Update net with bank statement actual credit received
        received_invoices[inv]["bank_net"] = info["net"]
        received_invoices[inv]["bank_date"] = info["date"]

# ─────────────────────────────────────────────
# STEP 3: PO -> Invoice mapping from detailed register
# ─────────────────────────────────────────────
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

# ─────────────────────────────────────────────
# STEP 4: Process each monthly sheet — keep ALL original columns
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

all_output_rows = []
EXTRA_HEADERS = [
    "RECONCILIATION STATUS",
    "PAYMENT SOURCE",
    "REGISTER PAYMENT DATE",
    "REGISTER GROSS AMOUNT",
    "REGISTER NET AMOUNT (After Tax)",
    "BANK STATEMENT NET RECEIVED",
    "BANK STATEMENT DATE"
]

for s in sheets_info:
    filepath = os.path.join(base_dir, s['filename'])
    if not os.path.exists(filepath):
        print(f"WARNING: File not found: {s['filename']}")
        continue

    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        reader = csv.reader(f)
        rows = list(reader)

    # Get header row and clean BOM
    header = [c.replace('\ufeff', '').strip() for c in rows[s['header_idx']]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}

    inv_idx    = col_map.get('INVOICE #', -1)
    po_idx     = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)

    # Write section header row
    if not all_output_rows:
        # First sheet: write full header
        all_output_rows.append(["MONTH"] + header + EXTRA_HEADERS)

    # Write a blank separator row between sheets
    all_output_rows.append([])
    all_output_rows.append([f"=== {s['name'].upper()} ==="] + [""] * (len(header) + len(EXTRA_HEADERS)))

    last_sr = None
    for r_idx, row in enumerate(rows[s['header_idx'] + 1:]):
        # Pad row to header length
        row_padded = list(row) + [""] * max(0, len(header) - len(row))

        sr_val = row_padded[0].strip() if row_padded else ""

        if sr_val:
            last_sr = sr_val

        if not last_sr or last_sr.upper() in ('SR #', 'SR#') or 'TOTAL' in last_sr.upper():
            continue

        # Skip completely empty rows and summary rows
        row_text = " ".join(row_padded).strip()
        if not row_text:
            continue
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL', 'SUMMARY', 'COMPLETED:', 'PENDING:', 'PAYMENT AWAITING')):
            continue

        inv_no = row_padded[inv_idx].strip() if inv_idx >= 0 and inv_idx < len(row_padded) else ""
        po_no  = row_padded[po_idx].strip()  if po_idx  >= 0 and po_idx  < len(row_padded) else ""
        status = row_padded[status_idx].strip() if status_idx >= 0 and status_idx < len(row_padded) else ""

        is_received   = False
        source        = ""
        matched_inv   = ""
        reg_date      = ""
        reg_gross     = ""
        reg_net       = ""
        bank_net      = ""
        bank_date     = ""

        # --- Check 1: Invoice field matches register or bank ---
        if inv_no and inv_no.upper() not in ("N/A", "PENDING", "RECEIVED", ""):
            inv_key = inv_no.upper().strip().replace("FES-BAl-", "FES-BAL-")
            # Direct match
            if inv_key in received_invoices:
                is_received = True
                matched_inv = inv_key
                info = received_invoices[inv_key]
                reg_date  = info.get("date", "")
                reg_gross = info.get("gross", "")
                reg_net   = info.get("net", "")
                bank_net  = info.get("bank_net", "")
                bank_date = info.get("bank_date", "")
                if inv_key in bank_credits:
                    source = "Bank Statement PDF + Register"
                else:
                    source = "FAST ENGINEERING MAR-26.csv Register"
            else:
                # Try partial match e.g. FES-BAL-1232-1232A -> FES-BAL-1232
                for part in inv_key.split("-"):
                    if part.isdigit():
                        test_key = "FES-BAL-" + part
                        if test_key in received_invoices:
                            is_received = True
                            matched_inv = test_key
                            info = received_invoices[test_key]
                            reg_date  = info.get("date", "")
                            reg_gross = info.get("gross", "")
                            reg_net   = info.get("net", "")
                            bank_net  = info.get("bank_net", "")
                            bank_date = info.get("bank_date", "")
                            source = "FAST ENGINEERING MAR-26.csv (partial match " + test_key + ")"
                            break

        # --- Check 2: PO number maps to a received invoice ---
        if not is_received and po_no and po_no.upper() not in ("N/A", "PENDING", ""):
            mapped_inv = po_to_inv.get(po_no, "")
            if mapped_inv and mapped_inv in received_invoices:
                is_received = True
                matched_inv = mapped_inv
                info = received_invoices[mapped_inv]
                reg_date  = info.get("date", "")
                reg_gross = info.get("gross", "")
                reg_net   = info.get("net", "")
                bank_net  = info.get("bank_net", "")
                bank_date = info.get("bank_date", "")
                source = "PO " + po_no + " maps to " + mapped_inv + " in Register"
                if mapped_inv in bank_credits:
                    source += " + Bank Statement PDF"

        # --- Check 3: Already marked Received in the CSV ---
        if not is_received and status.upper() in ("RECEIVED", "RECEVIED"):
            is_received = True
            source = "Already marked RECEIVED in " + s['name'] + " sheet"

        # Build final status
        final_status = "RECEIVED" if is_received else "PENDING"

        extra = [
            final_status,
            source if source else "Not found in Register or Bank Statement",
            reg_date,
            reg_gross,
            reg_net,
            bank_net,
            bank_date,
        ]

        all_output_rows.append([s['name']] + row_padded[:len(header)] + extra)

# ─────────────────────────────────────────────
# STEP 5: Write to output CSV
# ─────────────────────────────────────────────
out_path = os.path.join(base_dir, "FAST_ENG_RECONCILIATION_FULL.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerows(all_output_rows)

print(f"Full reconciliation CSV written to: {out_path}")

# Print quick stats
received_count = sum(1 for r in all_output_rows if len(r) > 6 and r[0] not in ("", "MONTH") and "===" not in str(r[0]) and r[-7] == "RECEIVED")
pending_count  = sum(1 for r in all_output_rows if len(r) > 6 and r[0] not in ("", "MONTH") and "===" not in str(r[0]) and r[-7] == "PENDING")
print(f"Total RECEIVED rows: {received_count}")
print(f"Total PENDING rows:  {pending_count}")
