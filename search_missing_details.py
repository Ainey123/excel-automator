import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

truly_missing = [
    "FES-BAL-1004", "FES-BAL-1005", "FES-BAL-1140", "FES-BAL-1146",
    "FES-BAL-1148", "FES-BAL-1165", "FES-BAL-1175", "FES-BAL-1184",
    "FES-BAL-1185", "FES-BAL-1191", "FES-BAL-1192", "FES-BAL-1195",
    "FES-BAL-1196", "FES-BAL-1197", "FES-BAL-1200", "FES-BAL-1223",
    "FES-BAL-1227", "FES-BAL-1228", "FES-BAL-1335",
    "FES-BAL-877",  "FES-BAL-881",  "FES-BAL-981",
    "FES-BAL-982",
]

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

# Let's print headers of po_register to see what columns we have
print("Header of detailed register:")
for i, col in enumerate(rows[0][:15]):
    print(f"  Col {i}: {col}")
for i, col in enumerate(rows[1][:15]):
    print(f"  Row 1 Col {i}: {col}")
for i, col in enumerate(rows[2][:15]):
    print(f"  Row 2 Col {i}: {col}")

print("\nSearching for the 23 missing invoices in detailed register:")
found_count = 0
for inv in truly_missing:
    for row_idx, r in enumerate(rows[3:], start=4):
        if len(r) < 3: continue
        r_inv = r[2].strip().upper()
        if r_inv == inv:
            found_count += 1
            print(f"Invoice: {inv}")
            print(f"  Row {row_idx}")
            print(f"  Details: {', '.join(r[:12])}")
print(f"Total found: {found_count} out of {len(truly_missing)}")
