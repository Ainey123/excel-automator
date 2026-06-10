import os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

try:
    import openpyxl
except ImportError:
    print("openpyxl is not installed. Trying to install it...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "openpyxl"])
    import openpyxl

print("=== SEARCHING ALL XLSX FILES FOR TIMERGARA / 114780 / 340,000 ===")
search_terms = ["114780", "TIMERGARA", "340000", "340,000", "5791"]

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
                        for term in search_terms:
                            if term.upper() in row_str:
                                print(f"File: [{f}] | Sheet: [{sheetname}] | Row {r_idx}: {row_str[:200]}")
                                break
            except Exception as e:
                # print(f"Error reading {f}: {e}")
                pass
print("Search complete.")
