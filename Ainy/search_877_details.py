import openpyxl, os, csv, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING ALL FILES FOR FES-BAL-877 ===")
search_terms = ["FES-BAL-877", "877"]

for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.xlsx') or f.endswith('.csv') or f.endswith('.txt'):
            filepath = os.path.join(root, f)
            try:
                if f.endswith('.xlsx'):
                    wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
                    for sheetname in wb.sheetnames:
                        sheet = wb[sheetname]
                        for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
                            row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
                            if "FES-BAL-877" in row_str:
                                print(f"File: [{f}] | Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
                else:
                    with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                        for line_no, line in enumerate(file, 1):
                            if "FES-BAL-877" in line:
                                print(f"File: [{f}] | Line {line_no}: {line.strip()[:200]}")
            except Exception as e:
                pass
