import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# ── 1. Read COMPLETE_PAYMENT_STATUS file ──────────────────────
complete_file = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
complete_invoices = []
with open(complete_file, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

for row in rows[1:]:
    if len(row) < 7:
        continue
    sl = row[0].strip()
    if not sl or not sl.isdigit():
        continue
    inv     = row[2].strip().upper()
    month   = row[1].strip()
    amount  = row[5].strip()
    status  = row[11].strip() if len(row) > 11 else ""
    remarks = row[12].strip() if len(row) > 12 else ""
    pay_date = row[10].strip() if len(row) > 10 else ""
    net_amt  = row[9].strip() if len(row) > 9 else ""
    complete_invoices.append({
        "sl":       sl,
        "inv":      inv,
        "month":    month,
        "amount":   amount,
        "status":   status,
        "remarks":  remarks,
        "pay_date": pay_date,
        "net":      net_amt,
    })

print("Total invoices in COMPLETE file:", len(complete_invoices))

# ── 2. Build index from monthly CSVs ──────────────────────────
sheets_info = [
    {"filename": "Customer Complaints & Payment Status 2026 jan.csv",
     "name": "January (Regular)", "header_idx": 0},
    {"filename": "Customer_Complaints___Payment_Status_2026freshJanuary.csv",
     "name": "January (Fresh)", "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 feb.csv",
     "name": "February", "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv",
     "name": "March", "header_idx": 12},
]

# inv_index: {invoice_no -> [{sheet, sr, row_no, branch, client, date, subject, pay_status, amount}]}
inv_index = {}

for s in sheets_info:
    filepath = os.path.join(base_dir, s["filename"])
    if not os.path.exists(filepath):
        continue
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        rows = list(csv.reader(f))

    header  = [c.replace('\ufeff','').strip() for c in rows[s["header_idx"]]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}

    inv_idx    = col_map.get('INVOICE #', -1)
    po_idx     = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)
    q_amt_idx  = col_map.get('QUOTATION AMOUNT', -1)
    inv_amt_idx= col_map.get('INVOICE AMOUNT', -1)
    net_amt_idx= col_map.get('NET AMOUNT', -1)
    branch_idx = col_map.get('BRANCH', -1)
    client_idx = col_map.get('CLIENT NAME', -1)
    date_idx   = col_map.get('DATE', -1)
    subj_idx   = col_map.get('TICKET # / SUBJECT', -1)
    compl_idx  = col_map.get('COMPLAIN STATUS', -1)
    service_idx= col_map.get('SERVICE REQUIRED', -1)

    def get(row_p, idx):
        return row_p[idx].strip() if 0 <= idx < len(row_p) else ""

    last_sr = None
    for row_no, row in enumerate(rows[s["header_idx"]+1:], start=s["header_idx"]+2):
        row_p = list(row) + [""] * max(0, len(header)-len(row))
        sr_val = row_p[0].strip()
        if sr_val:
            last_sr = sr_val
        if not last_sr or last_sr.upper() in ('SR #','SR#') or 'TOTAL' in last_sr.upper():
            continue
        row_text = " ".join(row_p).strip()
        if not row_text:
            continue
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL','SUMMARY','COMPLETED:','PENDING:','PAYMENT AWAITING','INPROCESS COMPLAINS')):
            continue

        inv_no = get(row_p, inv_idx).upper().replace("FES-BAl-","FES-BAL-")
        if not inv_no or inv_no in ("N/A","","INVOICE #"):
            continue

        entry = {
            "sheet":    s["name"],
            "sr":       last_sr,
            "row_no":   row_no,
            "branch":   get(row_p, branch_idx),
            "client":   get(row_p, client_idx),
            "date":     get(row_p, date_idx),
            "subject":  get(row_p, subj_idx)[:60],
            "service":  get(row_p, service_idx),
            "pay_status": get(row_p, status_idx),
            "compl_status": get(row_p, compl_idx),
            "amount":   get(row_p, q_amt_idx) or get(row_p, inv_amt_idx) or get(row_p, net_amt_idx),
        }

        # Store by invoice key (handle multi-part invoices like FES-BAL-1232-1232A)
        for part in [inv_no] + [inv_no.split("-")[0]+"-"+inv_no.split("-")[1]+"-"+p
                                  for p in inv_no.split("-")[2:] if p.isdigit()]:
            key = part.strip()
            if key not in inv_index:
                inv_index[key] = []
            if entry not in inv_index[key]:
                inv_index[key].append(entry)

# ── 3. Match & write output ──────────────────────────────────
out_path = os.path.join(base_dir, "COMPLETE_STATUS_TRACED_TO_CSV.csv")
output_rows = []

for ci in complete_invoices:
    inv     = ci["inv"]
    matches = inv_index.get(inv, [])

    # Try partial match (strip suffix)
    if not matches:
        parts = inv.split("-")
        if len(parts) >= 3:
            short = parts[0]+"-"+parts[1]+"-"+parts[2]
            matches = inv_index.get(short, [])

    # Try even shorter (just the number)
    if not matches:
        for key in inv_index:
            if inv in key or key in inv:
                matches = inv_index[key]
                break

    if matches:
        for m in matches:
            output_rows.append([
                # From COMPLETE_PAYMENT_STATUS file
                ci["sl"],
                ci["month"],
                ci["inv"],
                ci["amount"],
                ci["status"],
                ci["pay_date"],
                ci["net"],
                ci["remarks"],
                # Traced to monthly CSV
                "✅ FOUND",
                m["sheet"],
                m["sr"],
                "Row " + str(m["row_no"]),
                m["date"],
                m["client"],
                m["branch"],
                m["subject"],
                m["service"],
                m["compl_status"],
                m["pay_status"],
                m["amount"],
            ])
    else:
        output_rows.append([
            ci["sl"],
            ci["month"],
            ci["inv"],
            ci["amount"],
            ci["status"],
            ci["pay_date"],
            ci["net"],
            ci["remarks"],
            # Not found
            "❌ NOT FOUND IN MONTHLY CSVs",
            "", "", "", "", "", "", "", "", "", "", "",
        ])

with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        # COMPLETE FILE columns
        "SL#", "Month", "Invoice # (COMPLETE FILE)", "Invoice Amount",
        "Payment Status", "Payment Date", "Net Received", "Remarks",
        # TRACED columns
        "FOUND IN MONTHLY CSV?",
        "Monthly Sheet Name", "SR # in Monthly CSV", "CSV Row Number",
        "Complaint Date", "Client Name", "Branch Name",
        "Ticket / Subject", "Service Required",
        "Complain Status (in CSV)", "Payment Status (in CSV)",
        "Amount (in CSV)",
    ])
    writer.writerows(output_rows)

print("Saved: " + out_path)
print("Total matched rows: " + str(sum(1 for r in output_rows if r[8]=="✅ FOUND")))
print("Not found: " + str(sum(1 for r in output_rows if "NOT FOUND" in r[8])))
print()

# Quick summary
found_inv    = set(r[2] for r in output_rows if r[8]=="✅ FOUND")
missing_inv  = set(r[2] for r in output_rows if "NOT FOUND" in r[8])
print("=== FOUND (" + str(len(found_inv)) + " invoices) ===")
for inv in sorted(found_inv):
    rows_for = [r for r in output_rows if r[2]==inv and r[8]=="✅ FOUND"]
    sheets   = ", ".join(set(r[9]+" SR#"+r[10] for r in rows_for))
    print("  " + inv + " → " + sheets)
print()
print("=== NOT FOUND IN ANY MONTHLY CSV (" + str(len(missing_inv)) + " invoices) ===")
for inv in sorted(missing_inv):
    ci_row = next((r for r in output_rows if r[2]==inv), None)
    print("  " + inv + " | Amount: " + (ci_row[3] if ci_row else "?"))
