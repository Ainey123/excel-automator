import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR TICKET 137599 OR CODE 0225 ===")
for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r).upper()
    if "137599" in row_str or "0225" in row_str:
        print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Desc: [{r[11]}]")
