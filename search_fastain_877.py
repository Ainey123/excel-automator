import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

fastain_file = os.path.join(base_dir, "FastAin.csv")
with open(fastain_file, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== ALL ROWS IN FastAin.csv ===")
header = rows[0]
print(" | ".join(header))
print("-" * 120)

for idx, r in enumerate(rows[1:], start=2):
    row_str = " | ".join(r)
    # Print the row if it seems relevant or just print all of them if the file is small (the file is 11KB, so it has ~100 rows)
    if "ISLAMIC" in row_str.upper() or "877" in row_str or "151100" in row_str or "151,100" in row_str:
        print(f"Row {idx}: {row_str[:200]}")
