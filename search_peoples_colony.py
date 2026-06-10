import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR ITEM 3 (PEOPLES COLONY - 32,750) ===")
# Let's search for "Peoples" or "Colony" or "Peoples Colony" or "32750" or "27837" or "4912" in any column.
search_terms = ["PEOPLES", "COLONY", "32750", "27837", "4912"]

for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r).upper()
    for term in search_terms:
        if term in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34]}] | Desc: [{r[11] if len(r) > 11 else ''}]")
            break
