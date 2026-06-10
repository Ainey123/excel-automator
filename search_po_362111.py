import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("Header of detailed register:")
print(rows[0])
print(rows[1])
print(rows[2])

print("\nRows matching PO 362111:")
for i, r in enumerate(rows):
    if len(r) > 3 and r[3].strip() == "362111":
        print(f"Row {i}: {r}")
