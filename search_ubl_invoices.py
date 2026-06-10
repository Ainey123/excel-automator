import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

target_invoices = [
    "FES-UBL-740", "FES-UBL-749", "FES-UBL-757", 
    "FES-UBL-704", "FES-UBL-706", "FES-UBL-806", 
    "FES-UBL-867", "FES-UBL-866", "FES-UBL-817"
]

print("=== SEARCHING XLSX FOR UBL INVOICES ===")
wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)

for sheetname in wb.sheetnames:
    sheet = wb[sheetname]
    for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
        row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
        for inv in target_invoices:
            if inv.upper() in row_str:
                print(f"Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
                break
print("Search complete.")
