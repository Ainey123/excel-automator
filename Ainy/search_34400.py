import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR AMOUNTS RELATED TO 34,400 ===")
search_values = ["34400", "29240", "5160", "29,240", "5,160", "34,400"]

for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r)
    for val in search_values:
        if val in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt before Tax: [{r[22]}] | Net: [{r[34]}] | Desc: [{r[11]}]")
