import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR ANY OCCURRENCE OF PO 359392 ===")
for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r)
    if "359392" in row_str:
        print(f"Row {idx}: PO Field: [{r[3]}] | Invoice: [{r[2]}] | Amt: [{r[22]}] | Desc: [{r[11]}]")
