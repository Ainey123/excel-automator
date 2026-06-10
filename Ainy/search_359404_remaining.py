import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR REMAINING ITEMS OF PO 359404 ===")
# Item 1: 17,200 (Supplies portion: 14,620, Services: 2,580)
# Item 5: 12,500 (Supplies: 10,625, Services: 1,875)
# Item 6: 17,500 (Supplies: 14,875, Services: 2,625)
search_terms = ["17200", "14620", "2580", "12500", "10625", "1875", "17500", "14875", "2625"]

for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r)
    for term in search_terms:
        if term in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34]}] | Desc: [{r[11] if len(r) > 11 else ''}]")
            break
