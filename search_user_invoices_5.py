import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    rows = list(csv.reader(f))

target_invoices = [
    "FES-BAL-1227",
    "FES-BAL-877",
    "FES-BAL-1195",
    "FES-BAL-1197",
    "FES-BAL-1184",
    "FES-BAL-1228",
    "FES-BAL-1335"
]

print("=== SEARCHING REGISTER FOR INVOICES ===")
for idx, r in enumerate(rows):
    row_str = " | ".join(r).upper()
    for inv in target_invoices:
        if inv.upper() in row_str:
            print(f"Row {idx}: Invoice: [{r[2]}] | PO: [{r[3]}] | Amt: [{r[22]}] | Net: [{r[34] if len(r) > 34 else ''}] | Date: [{r[16] if len(r) > 16 else ''}] | Voucher: [{r[4] if len(r) > 4 else ''}]")
