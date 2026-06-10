import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

# ── 1. Parse FAST ENGINEERING MAR - 26.csv ──────────────────────
received_invoices = {}
with open(os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv"), 'r', encoding='utf-8', errors='ignore') as f:
    reg_rows = list(csv.reader(f))

current_pay_no = ""
for row in reg_rows[2:]:
    if len(row) < 10:
        continue
    if row[0].strip() and "Total" not in row[0] and "Grand" not in row[0]:
        current_pay_no = row[0].strip()
    inv  = row[4].strip().upper()
    date = row[3].strip()
    if inv.startswith("FES-") and date and date != "Payment Date":
        received_invoices[inv] = {
            "payment_no":  current_pay_no,
            "inv_voucher": row[1].strip(),
            "op_unit":     row[2].strip(),
            "date":        date,
            "gross":       row[6].strip(),
            "whst":        row[7].strip(),
            "wht":         row[8].strip(),
            "net":         row[9].strip(),
        }

print("=== Invoices from FAST ENGINEERING MAR - 26.csv ===")
for inv, d in received_invoices.items():
    pay  = d["payment_no"]
    vch  = d["inv_voucher"]
    dt   = d["date"]
    net  = d["net"]
    grss = d["gross"]
    print(inv + " | PayNo:" + pay + " | Voucher:" + vch + " | Date:" + dt + " | Gross:" + grss + " | Net:" + net)
