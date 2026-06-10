import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

target_invoices = ["FES-BAL-878", "FES-BAL-1191", "FES-BAL-1200"]

print("=== DETAILED BREAKDOWN OF TARGET INVOICES IN REGISTER ===")
for target_inv in target_invoices:
    print(f"\nInvoice: {target_inv}")
    total_val = 0.0
    for idx, r in enumerate(rows[3:], start=4):
        if len(r) < 35: continue
        inv = r[2].strip().upper()
        if inv == target_inv:
            po = r[3].strip()
            amt_bt = r[22].strip()
            val = float(amt_bt) if amt_bt else 0.0
            total_val += val
            wht = r[26].strip()
            whst = r[30].strip()
            pay_no = r[14].strip()
            print(f"  Row {idx:<4} | PO: {po:<10} | Amt before Tax: {val:,.2f} | WHT: {wht} | WHST: {whst} | Pay No: {pay_no}")
    print(f"  Total before Tax for {target_inv}: {total_val:,.2f}")
