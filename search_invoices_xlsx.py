import os, openpyxl, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

target_invoices = [
    "FES-BAL-1227", "1227",
    "FES-BAL-877", "877",
    "FES-BAL-1195", "1195",
    "FES-BAL-1197", "1197",
    "FES-BAL-1184", "1184",
    "FES-BAL-1228", "1228",
    "FES-BAL-1335", "1335"
]

print("=== SEARCHING XLSX FILES FOR THE TARGET INVOICES ===")
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.xlsx'):
            filepath = os.path.join(root, f)
            try:
                wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
                for sheetname in wb.sheetnames:
                    sheet = wb[sheetname]
                    for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
                        row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
                        for inv in target_invoices:
                            if f" {inv} " in f" {row_str} " or f"-{inv}" in row_str or f"BAL-{inv}" in row_str:
                                print(f"File: [{f}] | Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
                                break
            except Exception as e:
                pass

print("Search complete.")
