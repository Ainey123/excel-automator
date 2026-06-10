import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

target_terms = ["FES-BAL-1005", "710", "FES-BAL-1192"]

print("=== SEARCHING REGISTER FOR INVOICES ===")
for idx, r in enumerate(rows):
    row_str = " | ".join(r)
    for term in target_terms:
        if term in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt before Tax: [{r[22]}] | Net: [{r[34] if len(r) > 34 else ''}] | Payment Date: [{r[16] if len(r) > 16 else ''}] | Voucher: [{r[4] if len(r) > 4 else ''}] | Desc: [{r[11] if len(r) > 11 else ''}]")
            break
