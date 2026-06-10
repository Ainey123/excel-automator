import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# The 28 missing invoices
missing_invoices = [
    "FES-BAL-1004", "FES-BAL-1005", "FES-BAL-1140", "FES-BAL-1146",
    "FES-BAL-1148", "FES-BAL-1165", "FES-BAL-1175", "FES-BAL-1184",
    "FES-BAL-1185", "FES-BAL-1191", "FES-BAL-1192", "FES-BAL-1195",
    "FES-BAL-1196", "FES-BAL-1197", "FES-BAL-1200", "FES-BAL-1223",
    "FES-BAL-1227", "FES-BAL-1228", "FES-BAL-1335",
    "FES-BAL-820",  "FES-BAL-877",  "FES-BAL-878",
    "FES-BAL-880",  "FES-BAL-881",  "FES-BAL-981",
    "FES-BAL-982",  "FES-BAL-988",  "FES-UBL-1330",
]

# Read COMPLETE file for amounts/dates
complete_file = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
complete_data = {}
with open(complete_file, 'r', encoding='utf-8', errors='ignore') as f:
    for row in csv.reader(f):
        if len(row) < 7:
            continue
        sl = row[0].strip()
        if not sl or not sl.isdigit():
            continue
        inv = row[2].strip().upper()
        complete_data[inv] = {
            "sl": sl, "month": row[1].strip(), "amount": row[5].strip(),
            "status": row[11].strip() if len(row) > 11 else "",
            "pay_date": row[10].strip() if len(row) > 10 else "",
            "net": row[9].strip() if len(row) > 9 else "",
            "remarks": row[12].strip() if len(row) > 12 else "",
        }

# PO → Invoice mapping
po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
inv_to_po = {}
po_to_inv = {}
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    for r in list(csv.reader(f))[3:]:
        if len(r) < 4: continue
        inv = r[2].strip().upper()
        po  = r[3].strip()
        if inv in [m.upper() for m in missing_invoices] and po and po.lower() not in ("n/a","(blank)","p.o number",""):
            inv_to_po[inv] = po
            po_to_inv[po]  = inv

# Monthly sheets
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

# Only search SPECIFIC columns — Invoice #, PO Number, Expense On Site, Remarks
SEARCH_COLS = ['INVOICE #', 'P.O NUMBER', 'EXPENSE ON SITE', 'REMARKS',
               'FOLLOWUP UPDATE', 'FEEDBACK / REMARKS IF ANY', 'AUDIT REMARKS']

found_results = []
found_inv_keys = set()

for s in sheets_info:
    filepath = os.path.join(base_dir, s["filename"])
    if not os.path.exists(filepath): continue
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        rows = list(csv.reader(f))

    header  = [c.replace('\ufeff','').strip() for c in rows[s["header_idx"]]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}

    # Build search column indices (only relevant columns)
    search_indices = {col: col_map[col] for col in SEARCH_COLS if col in col_map}

    branch_idx = col_map.get('BRANCH', -1)
    date_idx   = col_map.get('DATE', -1)
    subj_idx   = col_map.get('TICKET # / SUBJECT', -1)
    inv_idx    = col_map.get('INVOICE #', -1)
    po_idx     = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)
    client_idx = col_map.get('CLIENT NAME', -1)
    amt_idx    = col_map.get('INVOICE AMOUNT', col_map.get('QUOTATION AMOUNT', -1))

    def get(row_p, idx):
        return row_p[idx].strip() if 0 <= idx < len(row_p) else ""

    last_sr = None
    for row_no, row in enumerate(rows[s["header_idx"]+1:], start=s["header_idx"]+2):
        row_p = list(row) + [""] * max(0, len(header)-len(row))
        sr_val = row_p[0].strip()
        if sr_val: last_sr = sr_val
        if not last_sr: continue
        row_text = " ".join(row_p).strip()
        if not row_text: continue
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL','SUMMARY','INPROCESS COMPLAINS','PAYMENT AWAITING')):
            continue

        # Only check specific relevant columns
        for col_name, ci in search_indices.items():
            if ci >= len(row_p): continue
            cell_val = row_p[ci].strip().upper()
            if not cell_val or cell_val in ("N/A",""):
                continue

            # Check each missing invoice
            for inv in missing_invoices:
                inv_key = inv.upper()
                # Direct invoice match
                if inv_key in cell_val:
                    result_key = inv + "|" + s["name"] + "|" + str(row_no)
                    if result_key not in found_inv_keys:
                        found_inv_keys.add(result_key)
                        found_results.append({
                            "invoice": inv,
                            "match_type": "Invoice # in " + col_name,
                            "sheet": s["name"], "sr": last_sr, "row_no": row_no,
                            "date": get(row_p, date_idx), "client": get(row_p, client_idx),
                            "branch": get(row_p, branch_idx), "subject": get(row_p, subj_idx)[:60],
                            "inv_csv": get(row_p, inv_idx), "po_csv": get(row_p, po_idx),
                            "status": get(row_p, status_idx), "amount": get(row_p, amt_idx),
                            "cell_found": col_name + ": " + row_p[ci].strip()[:60],
                        })

            # Check PO match
            cell_raw = row_p[ci].strip()
            if cell_raw in po_to_inv:
                mapped_inv = po_to_inv[cell_raw]
                result_key = mapped_inv + "|" + s["name"] + "|" + str(row_no) + "|PO"
                if result_key not in found_inv_keys:
                    found_inv_keys.add(result_key)
                    found_results.append({
                        "invoice": mapped_inv + " (via PO " + cell_raw + ")",
                        "match_type": "PO# " + cell_raw + " in " + col_name,
                        "sheet": s["name"], "sr": last_sr, "row_no": row_no,
                        "date": get(row_p, date_idx), "client": get(row_p, client_idx),
                        "branch": get(row_p, branch_idx), "subject": get(row_p, subj_idx)[:60],
                        "inv_csv": get(row_p, inv_idx), "po_csv": get(row_p, po_idx),
                        "status": get(row_p, status_idx), "amount": get(row_p, amt_idx),
                        "cell_found": col_name + ": " + cell_raw[:60],
                    })

# Determine truly missing
found_inv_names = set()
for r in found_results:
    base_inv = r["invoice"].split(" (via")[0].upper()
    found_inv_names.add(base_inv)

truly_missing = [inv for inv in missing_invoices if inv.upper() not in found_inv_names]

# Write CSV
out_path = os.path.join(base_dir, "MISSING_INVOICES_CLEAN_REPORT.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        "STATUS", "Invoice (COMPLETE file)", "SL#", "Month",
        "Invoice Amount", "Payment Date", "Net Received",
        "How Matched",
        "Sheet Found In", "SR #", "CSV Row#",
        "Complaint Date", "Client", "Branch", "Ticket/Subject",
        "Invoice# in CSV", "PO# in CSV", "Payment Status in CSV",
        "Amount in CSV", "Exact Column & Value Found"
    ])

    # Found rows
    for r in found_results:
        inv_base = r["invoice"].split(" (via")[0].upper()
        cd = complete_data.get(inv_base, {})
        writer.writerow([
            "✅ FOUND", r["invoice"],
            cd.get("sl",""), cd.get("month",""), cd.get("amount",""),
            cd.get("pay_date",""), cd.get("net",""),
            r["match_type"],
            r["sheet"], r["sr"], "Row " + str(r["row_no"]),
            r["date"], r["client"], r["branch"], r["subject"],
            r["inv_csv"], r["po_csv"], r["status"], r["amount"],
            r["cell_found"]
        ])

    # Truly missing rows
    for inv in truly_missing:
        cd = complete_data.get(inv.upper(), {})
        writer.writerow([
            "❌ NOT IN ANY MONTHLY CSV", inv,
            cd.get("sl",""), cd.get("month",""), cd.get("amount",""),
            cd.get("pay_date",""), cd.get("net",""),
            "No match found in Invoice#, PO#, Expense, or Remarks columns",
            "", "", "", "", "", "", "", "", "", "", "", ""
        ])

print("Saved: " + out_path)
print("Found: " + str(len(found_results)) + " matches")
print("Truly missing from all monthly CSVs: " + str(len(truly_missing)))
print()
print("=== FOUND ===")
for r in found_results:
    print("  " + r["invoice"] + " → " + r["sheet"] + " SR#" + r["sr"] + " | " + r["branch"] + " | " + r["match_type"])
print()
print("=== TRULY MISSING (not in ANY column of any monthly CSV) ===")
for inv in truly_missing:
    cd = complete_data.get(inv.upper(), {})
    print("  " + inv + " | Amount: " + cd.get("amount","?") + " | Paid: " + cd.get("pay_date","?") + " | Net: " + cd.get("net","?"))
