import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR ITEM 2 (PEOPLES COLONY - 54,000) ===")
# Search terms
search_terms = ["126783", "54000", "45900", "8100"] # 54000 * 0.85 = 45900, 54000 * 0.15 = 8100

for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r).upper()
    for term in search_terms:
        if term in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34] if len(r) > 34 else ''}] | Date: [{r[16] if len(r) > 16 else ''}] | Voucher: [{r[4] if len(r) > 4 else ''}] | Desc: [{r[11] if len(r) > 11 else ''}]")
            break
