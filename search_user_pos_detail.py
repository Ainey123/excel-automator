import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

target_pos = ["369241", "364276", "363089"]

print(f"{'Row':<6} | {'Invoice #':<15} | {'PO #':<10} | {'Line':<4} | {'Line Type':<8} | {'Amt before Tax':<15} | {'Net Payment':<12} | {'Payment No':<12} | {'Payment Date':<12}")
print("-" * 110)
for idx, r in enumerate(rows[3:], start=4):
    if len(r) < 35: continue
    po = r[3].strip()
    if po in target_pos:
        inv = r[2].strip()
        line = r[19].strip()
        ltype = r[20].strip()
        amt_bt = r[22].strip()
        net = r[34].strip()
        pay_no = r[14].strip()
        pay_date = r[16].strip()
        print(f"{idx:<6} | {inv:<15} | {po:<10} | {line:<4} | {ltype:<8} | {amt_bt:<15} | {net:<12} | {pay_no:<12} | {pay_date:<12}")
