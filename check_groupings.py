import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
filepath = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")

with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

print("=== INVOICES WITH PAYMENT DATE 27-FEB-26 ===")
sum_27_feb = 0
for idx, r in enumerate(rows[1:], start=2):
    if len(r) < 11: continue
    date = r[10].strip()
    if "27-Feb" in date or "27-FEB" in date:
        net = float(r[9].strip() or 0)
        sum_27_feb += net
        print(f"Row {idx}: Inv: {r[2]:<15} | Gross: {r[5]:<10} | Net: {net:<10} | OU: {r[4]:<30}")
print(f"Total Sum of 27-Feb invoices: {sum_27_feb}")

print("\n=== INVOICES WITH PAYMENT DATE 19-MAR-26 ===")
sum_19_mar = 0
for idx, r in enumerate(rows[1:], start=2):
    if len(r) < 11: continue
    date = r[10].strip()
    if "19-Mar" in date or "19-MAR" in date:
        net = float(r[9].strip() or 0)
        sum_19_mar += net
        print(f"Row {idx}: Inv: {r[2]:<15} | Gross: {r[5]:<10} | Net: {net:<10} | OU: {r[4]:<30}")
print(f"Total Sum of 19-Mar invoices: {sum_19_mar}")
