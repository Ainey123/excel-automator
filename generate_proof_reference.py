import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# ── 1. Parse FAST ENGINEERING MAR - 26.csv ──────────────────────
received_invoices = {}
with open(os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv"), 'r', encoding='utf-8', errors='ignore') as f:
    reg_rows = list(csv.reader(f))

current_pay_no = ""
for row in reg_rows[2:]:
    if len(row) < 10:
        continue
    if row[0].strip() and "Total" not in row[0] and "Grand" not in row[0]:
        current_pay_no = row[0].strip()
    inv  = row[4].strip().upper()
    date = row[3].strip()
    if inv.startswith("FES-") and date and date != "Payment Date":
        received_invoices[inv] = {
            "payment_no":  current_pay_no,
            "inv_voucher": row[1].strip(),
            "op_unit":     row[2].strip(),
            "date":        date,
            "gross":       row[6].strip(),
            "whst":        row[7].strip(),
            "wht":         row[8].strip(),
            "net":         row[9].strip(),
        }

# ── 2. Bank Statement PDF credits ──────────────────────
bank_credits = {
    "FES-BAL-1368": {"bank_date": "21-Apr-2026", "bank_amount": "81,461.35",   "bank_desc": "Ac Transfer Cr FundTransfer"},
    "FES-BAL-982":  {"bank_date": "22-Apr-2026", "bank_amount": "70,223.00",   "bank_desc": "IBFT From CMS FINANCE PK80ALFH00760010"},
    "FES-BAL-1366": {"bank_date": "24-Apr-2026", "bank_amount": "439,329.03",  "bank_desc": "Ac Transfer Cr FundTransfer"},
    "FES-BAL-1148": {"bank_date": "28-Apr-2026", "bank_amount": "74,572.09",   "bank_desc": "IBFT From BULK ALFH007600100734"},
    "FES-BAL-1351": {"bank_date": "07-May-2026", "bank_amount": "558,951.23",  "bank_desc": "Ac Transfer Cr FundTransfer"},
    "FES-BAL-880":  {"bank_date": "11-May-2026", "bank_amount": "148,399.53",  "bank_desc": "Ac Transfer Cr- Finance FINAL BILL"},
}
# Add bank-statement-only invoices to received_invoices
for inv, bc in bank_credits.items():
    if inv not in received_invoices:
        received_invoices[inv] = {
            "payment_no":  "Bank Statement PDF",
            "inv_voucher": "",
            "op_unit":     "BAFL Pakistan Conventional - OU",
            "date":        bc["bank_date"],
            "gross":       "",
            "whst":        "",
            "wht":         "",
            "net":         bc["bank_amount"],
        }

# ── 3. PO → Invoice mapping ──────────────────────
detailed_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
po_to_inv = {}
with open(detailed_register, 'r', encoding='utf-8', errors='ignore') as f:
    d_rows = list(csv.reader(f))
for r in d_rows[3:]:
    if len(r) < 4:
        continue
    inv = r[2].strip().upper()
    po  = r[3].strip()
    if inv and po and po.lower() not in ("n/a", "(blank)", "p.o number", ""):
        po_to_inv[po] = inv

# ── 4. Process monthly sheets ──────────────────────
sheets_info = [
    {"filename": "Customer Complaints & Payment Status 2026 jan.csv",         "name": "January (Regular)", "header_idx": 0},
    {"filename": "Customer_Complaints___Payment_Status_2026freshJanuary.csv", "name": "January (Fresh)",   "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 feb.csv",         "name": "February",          "header_idx": 0},
    {"filename": "Customer Complaints & Payment Status 2026 ainy_updatedmarch.csv", "name": "March",       "header_idx": 12},
]

all_rows = []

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
    branch_idx = col_map.get('BRANCH', -1)
    client_idx = col_map.get('CLIENT NAME', -1)
    date_idx   = col_map.get('DATE', -1)
    subj_idx   = col_map.get('TICKET # / SUBJECT', -1)
    compl_idx  = col_map.get('COMPLAIN STATUS', -1)

    last_sr = None
    for row in rows[s["header_idx"]+1:]:
        row_p = list(row) + [""] * max(0, len(header) - len(row))
        sr_val = row_p[0].strip()
        if sr_val:
            last_sr = sr_val
        if not last_sr or last_sr.upper() in ('SR #','SR#') or 'TOTAL' in last_sr.upper():
            continue
        row_text = " ".join(row_p).strip()
        if not row_text:
            continue
        if any(kw in row_text.upper() for kw in ('GRAND TOTAL','SUMMARY','COMPLETED:','PENDING:','PAYMENT AWAITING')):
            continue

        def get(idx): return row_p[idx].strip() if 0 <= idx < len(row_p) else ""

        inv_no  = get(inv_idx)
        po_no   = get(po_idx)
        status  = get(status_idx)
        branch  = get(branch_idx)
        client  = get(client_idx)
        q_amt   = get(q_amt_idx)
        inv_amt = get(inv_amt_idx)
        date_v  = get(date_idx)
        subject = get(subj_idx)[:80]
        compl_s = get(compl_idx)

        # Skip already-received rows in CSV
        if status.upper() in ("RECEIVED","RECEVIED"):
            continue

        # ── Match logic ──
        is_received = False
        matched_inv = ""
        how_matched = ""
        reg_info    = {}
        bank_info   = {}

        # Check invoice field
        if inv_no and inv_no.upper() not in ("N/A","PENDING","RECEIVED",""):
            inv_key = inv_no.upper().replace("FES-BAl-","FES-BAL-")
            if inv_key in received_invoices:
                is_received = True
                matched_inv = inv_key
                how_matched = "Invoice # direct match"
                reg_info    = received_invoices[inv_key]
            else:
                for part in inv_key.split("-"):
                    if part.isdigit():
                        test = "FES-BAL-" + part
                        if test in received_invoices:
                            is_received = True
                            matched_inv = test
                            how_matched = "Invoice # partial → " + test
                            reg_info    = received_invoices[test]
                            break

        # Check PO field
        if not is_received and po_no and po_no.upper() not in ("N/A","PENDING",""):
            mapped = po_to_inv.get(po_no,"")
            if mapped and mapped in received_invoices:
                is_received = True
                matched_inv = mapped
                how_matched = "PO# " + po_no + " → Invoice " + mapped
                reg_info    = received_invoices[mapped]

        if not is_received:
            continue

        # Bank proof
        if matched_inv in bank_credits:
            bank_info = bank_credits[matched_inv]

        # Determine confirmed by
        if matched_inv in bank_credits and reg_info.get("payment_no","") != "Bank Statement PDF":
            confirmed_by = "FAST ENGINEERING MAR-26.csv + Bank Statement PDF"
        elif matched_inv in bank_credits:
            confirmed_by = "Bank Statement PDF only"
        else:
            confirmed_by = "FAST ENGINEERING MAR-26.csv"

        amount = q_amt if q_amt else inv_amt

        all_rows.append([
            # ─── YOUR CSV DATA ───────────────────────────────
            s["name"],            # A: Month Sheet
            last_sr,              # B: SR # in your CSV
            date_v,               # C: Complaint Date
            client,               # D: Client
            branch,               # E: Branch
            subject,              # F: Ticket/Subject
            inv_no or "N/A",      # G: Invoice # in your CSV
            po_no  or "N/A",      # H: PO # in your CSV
            amount or "N/A",      # I: Amount in your CSV
            status or "(blank)",  # J: Current wrong status
            compl_s or "N/A",     # K: Complain status

            # ─── HOW MATCHED ─────────────────────────────────
            how_matched,          # L: Match method
            matched_inv,          # M: Invoice confirmed

            # ─── REGISTER PROOF (FAST ENG MAR-26.csv) ────────
            reg_info.get("payment_no",""),   # N: Payment No
            reg_info.get("inv_voucher",""),  # O: Invoice Voucher No
            reg_info.get("op_unit",""),      # P: Operating Unit
            reg_info.get("date",""),         # Q: Payment Date in Register
            reg_info.get("gross",""),        # R: Gross Amount
            reg_info.get("whst",""),         # S: WHST Deducted
            reg_info.get("wht",""),          # T: WHT Deducted
            reg_info.get("net",""),          # U: Net Amount Paid

            # ─── BANK STATEMENT PDF PROOF ─────────────────────
            bank_info.get("bank_date","NOT IN BANK STATEMENT"),   # V: Bank Credit Date
            bank_info.get("bank_amount",""),                       # W: Bank Credit Amount
            bank_info.get("bank_desc",""),                         # X: Bank Transaction Description

            # ─── FINAL VERDICT ────────────────────────────────
            confirmed_by,         # Y: Confirmed by
            "✅ UPDATE TO: RECEIVED",  # Z: Action needed
        ])

# ── 5. Write CSV ──────────────────────────────────────────
out_path = os.path.join(base_dir, "PAYMENT_PROOF_REFERENCE.csv")
with open(out_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        # YOUR CSV DATA
        "A: MONTH (SHEET)", "B: SR # in CSV", "C: COMPLAINT DATE",
        "D: CLIENT", "E: BRANCH NAME", "F: TICKET / SUBJECT",
        "G: INVOICE # (in CSV)", "H: PO # (in CSV)", "I: AMOUNT (in CSV)",
        "J: CSV STATUS (WRONG - needs update)", "K: COMPLAIN STATUS",
        # MATCH
        "L: HOW MATCHED", "M: CONFIRMED INVOICE #",
        # REGISTER PROOF
        "N: REG - Payment No (FAST ENG MAR-26)",
        "O: REG - Invoice Voucher No",
        "P: REG - Operating Unit",
        "Q: REG - Payment Date",
        "R: REG - Gross Amount",
        "S: REG - WHST Deducted",
        "T: REG - WHT Deducted",
        "U: REG - Net Amount After Tax",
        # BANK PROOF
        "V: BANK PDF - Credit Date",
        "W: BANK PDF - Credit Amount",
        "X: BANK PDF - Transaction Description",
        # VERDICT
        "Y: CONFIRMED BY",
        "Z: ACTION NEEDED",
    ])
    writer.writerows(all_rows)

print("File saved: " + out_path)
print("Total rows: " + str(len(all_rows)))
print()

from collections import Counter
counts = Counter(r[0] for r in all_rows)
for sheet, count in counts.items():
    print("  " + sheet + ": " + str(count) + " rows")
