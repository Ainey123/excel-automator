import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

search_amounts = ["89000", "89,000", "95980", "95,980"]

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
print("=== SEARCHING XLSX FOR AMOUNTS ===")
for sheetname in wb.sheetnames:
    sheet = wb[sheetname]
    for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
        row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
        for amt in search_amounts:
            if amt in row_str:
                print(f"Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
                break
print("Search complete.")
