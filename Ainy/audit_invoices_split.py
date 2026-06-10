import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

# Let's sum up "Amount before Sales Tax" (Col 22) and check POs for FES-BAL-1200 and FES-BAL-988
invoices_to_check = ["FES-BAL-1200", "FES-BAL-988"]

for check_inv in invoices_to_check:
    print(f"\n==========================================")
    print(f"DETAILS FOR INVOICE: {check_inv}")
    print(f"==========================================")
    total_before_tax = 0.0
    matching_rows = []
    
    for idx, r in enumerate(rows[3:], start=4):
        if len(r) < 35: continue
        inv = r[2].strip().upper()
        if inv == check_inv:
            po = r[3].strip()
            amt_str = r[22].strip()
            val = float(amt_str) if amt_str else 0.0
            total_before_tax += val
            matching_rows.append((idx, po, val))
            
    print(f"Total Amount before Sales Tax (Gross): {total_before_tax:,.2f}")
    print("Lines:")
    for idx, po, val in matching_rows:
        print(f"  Row {idx:<4} | PO: {po:<10} | Amount: {val:,.2f}")
