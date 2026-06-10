import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Fast.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
sheet = wb["Sheet1"]

print("=== SEARCHING Fast.xlsx FOR 877 / 151,100 ===")
search_terms = ["877", "151100", "151,100"]

for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
    row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
    for term in search_terms:
        if term in row_str:
            print(f"Row {r_idx}: {row_str}")
            break
print("Search complete.")
