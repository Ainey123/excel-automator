import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
filepath = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")

target_invoices = [
    "FES-BAL-1227",
    "FES-BAL-877",
    "FES-BAL-1195",
    "FES-BAL-1197",
    "FES-BAL-1184",
    "FES-BAL-1228",
    "FES-BAL-1335"
]

with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

# Let's print the headers
print("Columns:")
print(" | ".join(rows[0]))
print("-" * 120)

for idx, r in enumerate(rows[1:], start=2):
    if len(r) < 3: continue
    inv = r[2].strip()
    if inv in target_invoices:
        print(f"Row {idx}: {inv:<15} | Gross: {r[5]:<10} | Net: {r[9]:<10} | Date: {r[10]:<10} | OU: {r[4]:<30} | Bank: {r[13] if len(r) > 13 else ''}")
