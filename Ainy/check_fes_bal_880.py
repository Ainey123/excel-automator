import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== DETAILS FOR INVOICE FES-BAL-880 ===")
for idx, r in enumerate(rows[3:], start=4):
    if len(r) < 35: continue
    inv = r[2].strip().upper()
    if inv == "FES-BAL-880":
        print(f"Row {idx}: PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34]}] | Payment Date: [{r[16]}] | Payment No: [{r[14]}]")
