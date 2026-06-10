import openpyxl, os, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
search_terms = ["112255", "143992"]

print("=== SEARCHING XLSX FOR PO 112255 / TICKET 143992 ===")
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
                                print(f"File: [{f}] | Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
                                break
            except Exception as e:
                pass
print("Search complete.")
