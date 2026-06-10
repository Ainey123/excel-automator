import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== ALL REGISTER ROWS CONTAINING '359402' ===")
count = 0
for idx, r in enumerate(rows):
    row_str = " | ".join(r)
    if "359402" in row_str:
        count += 1
        print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34]}] | Desc: [{r[11] if len(r) > 11 else ''}]")
print(f"Total rows found: {count}")
