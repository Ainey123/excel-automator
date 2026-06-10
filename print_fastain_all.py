import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

fastain_file = os.path.join(base_dir, "FastAin.csv")
with open(fastain_file, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print(f"=== ALL {len(rows)} ROWS IN FastAin.csv ===")
for idx, r in enumerate(rows):
    if len(r) < 15: continue
    print(f"Row {idx:<2}: PO: {r[0]:<10} | Date: {r[9]:<16} | Amt: {r[13]:<12} | Desc: {r[3][:100]}")
