import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
sheet = wb["Feb 2026"]
rows = list(sheet.iter_rows(values_only=True))

print("=== DETAIL OF ROW 89 IN FEB 2026 SHEET ===")
row_89 = rows[88]
for col_idx, val in enumerate(row_89):
    if val is not None:
        print(f"Col {col_idx}: {val}")
