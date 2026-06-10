import os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

po_register = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
print("=== SEARCHING REGISTER FOR FES-BAL-1320 ===")
try:
    with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, r in enumerate(csv.reader(f)):
            row_str = " | ".join(r)
            if "1320" in row_str or "115125" in row_str:
                print(f"Row {idx}: {row_str[:250]}")
except Exception as e:
    print(f"Error: {e}")
