import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

complete_file = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
with open(complete_file, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

target_invs = ["FES-BAL-878", "FES-BAL-1191", "FES-BAL-1200"]

print("=== TARGET INVOICE DETAILS IN COMPLETE_PAYMENT_STATUS ===")
for r in rows:
    if len(r) > 2:
        inv = r[2].strip().upper()
        if any(target in inv for target in target_invs):
            print(r)
