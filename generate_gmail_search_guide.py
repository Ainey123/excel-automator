import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

truly_missing = [
    "FES-BAL-1004", "FES-BAL-1005", "FES-BAL-1140", "FES-BAL-1146",
    "FES-BAL-1148", "FES-BAL-1165", "FES-BAL-1175", "FES-BAL-1184",
    "FES-BAL-1185", "FES-BAL-1191", "FES-BAL-1192", "FES-BAL-1195",
    "FES-BAL-1196", "FES-BAL-1197", "FES-BAL-1200", "FES-BAL-1223",
    "FES-BAL-1227", "FES-BAL-1228", "FES-BAL-1335",
    "FES-BAL-877",  "FES-BAL-881",  "FES-BAL-981",
    "FES-BAL-982",
]

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

# inv_to_pos = {invoice -> set(po_numbers)}
inv_to_pos = {inv: set() for inv in truly_missing}

for r in rows[3:]:
    if len(r) < 4: continue
    inv = r[2].strip().upper()
    po  = r[3].strip()
    if inv in inv_to_pos and po and po.lower() not in ("n/a", "(blank)", "p.o number", ""):
        inv_to_pos[inv].add(po)

print("Writing Gmail search guide...")

out_guide_path = os.path.join(base_dir, "GMAIL_SEARCH_GUIDE_FOR_MISSING_PAYMENTS.csv")
with open(out_guide_path, 'w', newline='', encoding='utf-8-sig') as f:
    writer = csv.writer(f)
    writer.writerow([
        "Invoice #", "Amount (Gross)", "Payment Date (Register)",
        "Associated PO Numbers (from Register)",
        "Gmail Search Query Options"
    ])

    # Read COMPLETE file for additional metadata
    complete_file = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
    complete_data = {}
    with open(complete_file, 'r', encoding='utf-8', errors='ignore') as cf:
        for crow in csv.reader(cf):
            if len(crow) < 7: continue
            sl = crow[0].strip()
            if not sl or not sl.isdigit(): continue
            c_inv = crow[2].strip().upper()
            complete_data[c_inv] = {
                "amount": crow[5].strip(),
                "pay_date": crow[10].strip() if len(crow) > 10 else "",
            }

    for inv in truly_missing:
        pos = sorted(list(inv_to_pos[inv]))
        pos_str = ", ".join(pos) if pos else "No PO found in register"

        c_info = complete_data.get(inv, {"amount": "Unknown", "pay_date": "Unknown"})
        amt = c_info["amount"]
        pdate = c_info["pay_date"]

        # Formulate Gmail search queries
        queries = []
        queries.append(f'"{inv}"')
        for po in pos:
            queries.append(f'"{po}"')

        # Add queries targeting specific numbers/dates/amounts
        gmail_query = " OR ".join(queries)

        writer.writerow([
            inv, amt, pdate, pos_str, gmail_query
        ])
        print(f"  {inv} | POs: {pos_str} | Query: {gmail_query}")

print(f"Gmail search guide saved to: {out_guide_path}")
