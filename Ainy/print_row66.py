import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
sheet = wb["Jan 2026"]
rows = list(sheet.iter_rows(values_only=True))

print("=== DETAIL OF ROW 66 IN JAN 2026 SHEET ===")
row_66 = rows[65]
for col_idx, val in enumerate(row_66):
    if val is not None:
        print(f"Col {col_idx}: {val}")
