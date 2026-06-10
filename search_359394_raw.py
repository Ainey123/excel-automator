import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== ALL REGISTER ROWS CONTAINING '359394' ===")
count = 0
for idx, r in enumerate(rows):
    row_str = " | ".join(r)
    if "359394" in row_str:
        count += 1
        print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt before Tax: [{r[22]}] | Net: [{r[34]}] | Payment Date: [{r[16]}] | Voucher: [{r[4]}]")
print(f"Total rows found: {count}")
