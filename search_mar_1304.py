import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
mar_file = os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv")

print("=== SEARCHING MAR FILE FOR 1304 ===")
try:
    with open(mar_file, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, r in enumerate(csv.reader(f)):
            row_str = " | ".join(r)
            if "1304" in row_str or "15733" in row_str.replace(",", ""):
                print(f"Row {idx}: {row_str}")
except Exception as e:
    pass
