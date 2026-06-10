import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== SEARCHING REGISTER FOR ITEM 3 (NAROWAL BRANCH - 34,400) ===")
# Item 3 is 34,400.00. Standard split for 15% WHT is 85% supplies (29,240) and 15% services (5,160) or similar.
# Let's search for "Narowal" or "Circular Road" (case-insensitive) in any column of the register.
for idx, r in enumerate(rows[3:], start=4):
    row_str = " | ".join(r).upper()
    if "NAROWAL" in row_str or "CIRCULAR" in row_str or "34400" in row_str or "29240" in row_str:
        print(f"Row {idx}: {r[:15]}")
