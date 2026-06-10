import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# The 28 invoices NOT found in monthly CSVs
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

# Also look up PO numbers from payment register for these invoices
po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
inv_to_po = {}
po_to_inv_rev = {}
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    d_rows = list(csv.reader(f))
for r in d_rows[3:]:
    if len(r) < 5:
        continue
    inv = r[2].strip().upper()
    po  = r[3].strip()
    if inv and po and po.lower() not in ("n/a","(blank)","p.o number",""):
        if inv in [m.upper() for m in missing_invoices]:
            inv_to_po[inv] = po
            po_to_inv_rev[po] = inv

print("PO numbers found for missing invoices:")
for inv, po in inv_to_po.items():
    print("  " + inv + " → PO: " + po)
print()

# Search ALL columns in all monthly CSVs for these invoice numbers and PO numbers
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

all_search_terms = {}
for inv in missing_invoices:
    all_search_terms[inv.upper()] = inv
    # Also search just the number part
    parts = inv.upper().split("-")
    if len(parts) >= 3:
        num = parts[-1]
        if num.isdigit():
            all_search_terms[num] = inv

for po, inv in po_to_inv_rev.items():
    if po:
        all_search_terms[po] = inv + " (via PO " + po + ")"

found_rows = []
not_found_invs = {inv.upper(): True for inv in missing_invoices}

for s in sheets_info:
    filepath = os.path.join(base_dir, s["filename"])
    if not os.path.exists(filepath):
        continue
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        rows = list(csv.reader(f))

    header = [c.replace('\ufeff','').strip() for c in rows[s["header_idx"]]]
    col_map = {col.upper(): idx for idx, col in enumerate(header)}

    branch_idx = col_map.get('BRANCH', -1)
    date_idx   = col_map.get('DATE', -1)
    subj_idx   = col_map.get('TICKET # / SUBJECT', -1)
    inv_idx    = col_map.get('INVOICE #', -1)
    po_idx     = col_map.get('P.O NUMBER', -1)
    status_idx = col_map.get('PAYMENT STATUS', -1)
    client_idx = col_map.get('CLIENT NAME', -1)

    def get(row_p, idx):
        return row_p[idx].strip() if 0 <= idx < len(row_p) else ""

    last_sr = None
    for row_no, row in enumerate(rows[s["header_idx"]+1:], start=s["header_idx"]+2):
        row_p = list(row) + [""] * max(0, len(header)-len(row))
        sr_val = row_p[0].strip()
        if sr_val:
            last_sr = sr_val
        if not last_sr:
            continue

        # Join ALL cell values in this row for searching
        full_row_text = " | ".join(row_p).upper()

        for term, label in all_search_terms.items():
            if term in full_row_text:
                # Find which columns contain the match
                cols_found = []
                for ci, cell in enumerate(row_p):
                    if term in cell.upper():
                        col_name = header[ci] if ci < len(header) else ("Col"+str(ci))
                        cols_found.append(col_name + ": [" + cell.strip() + "]")

                inv_key = label.split(" (via")[0].upper()
                not_found_invs.pop(inv_key, None)

                found_rows.append({
                    "invoice":    label,
                    "term_found": term,
                    "sheet":      s["name"],
                    "sr":         last_sr,
                    "row_no":     row_no,
                    "date":       get(row_p, date_idx),
                    "client":     get(row_p, client_idx),
                    "branch":     get(row_p, branch_idx),
                    "subject":    get(row_p, subj_idx)[:60],
                    "inv_in_csv": get(row_p, inv_idx),
                    "po_in_csv":  get(row_p, po_idx),
                    "status":     get(row_p, status_idx),
                    "cols_found": " | ".join(cols_found),
                })

# De-duplicate
seen = set()
unique_rows = []
for r in found_rows:
    key = r["invoice"] + "|" + r["sheet"] + "|" + str(r["row_no"])
    if key not in seen:
        seen.add(key)
        unique_rows.append(r)

# Write output CSV
out_path = os.path.join(base_dir, "MISSING_INVOICES_ALL_COLUMN_SEARCH.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        "Invoice (from COMPLETE file)", "Search Term Used",
        "Sheet Name", "SR #", "CSV Row Number",
        "Date", "Client", "Branch", "Ticket/Subject",
        "Invoice # col in CSV", "PO # col in CSV", "Payment Status in CSV",
        "Exact Columns Where Found"
    ])
    for r in unique_rows:
        writer.writerow([
            r["invoice"], r["term_found"],
            r["sheet"], r["sr"], "Row " + str(r["row_no"]),
            r["date"], r["client"], r["branch"], r["subject"],
            r["inv_in_csv"], r["po_in_csv"], r["status"],
            r["cols_found"]
        ])

print("Saved: " + out_path)
print("Rows found across all columns: " + str(len(unique_rows)))
print()
print("=== STILL NOT FOUND ANYWHERE ===")
for inv in not_found_invs:
    print("  " + inv + " — not in any column of any monthly CSV")
print()
print("=== FOUND (with location) ===")
last_inv = ""
for r in unique_rows:
    if r["invoice"] != last_inv:
        print()
        print("Invoice: " + r["invoice"])
        last_inv = r["invoice"]
    print("  " + r["sheet"] + " | SR#" + r["sr"] + " | Row " + str(r["row_no"]) + " | Branch: " + r["branch"] + " | Found in: " + r["cols_found"][:80])
