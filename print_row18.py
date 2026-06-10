import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
xlsx_path = os.path.join(base_dir, "Customer Complaints & Payment Status 2026 ainy14.xlsx")

wb = openpyxl.load_workbook(xlsx_path, read_only=True, data_only=True)
sheet = wb["April 2026"]

print("=== DETAIL OF ROW 18 IN APRIL 2026 SHEET ===")
rows = list(sheet.iter_rows(values_only=True))
# Let's print the headers first
headers = rows[12] # Header is on index 12 based on the row 18 index
print("Headers:")
print(" | ".join([str(h) for h in headers if h is not None]))
print("-" * 120)

# Print row 18 (index 17)
row_18 = rows[17]
print("Row 18:")
print(" | ".join([str(c) for c in row_18]))
