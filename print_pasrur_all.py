import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)

print("=== ALL MATCHING ROWS FOR 'PASRUR ROAD' ===")
for sheetname in wb.sheetnames:
    sheet = wb[sheetname]
    for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
        row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
        if "PASRUR ROAD" in row_str:
            print(f"Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
