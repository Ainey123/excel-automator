import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
sheet = wb["April 2026"]
rows = list(sheet.iter_rows(values_only=True))

print("=== DETAIL OF ROW 64 IN APRIL 2026 SHEET ===")
row_64 = rows[63] # 0-indexed row 64 is index 63
for col_idx, val in enumerate(row_64):
    if val is not None:
        print(f"Col {col_idx}: {val}")
