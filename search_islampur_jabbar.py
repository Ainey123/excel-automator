import os, csv, openpyxl, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
search_terms = ["118222", "Islampur", "Jabbar", "239590", "239,590", "5792"]

print("=== SEARCHING CSV/TXT FILES FOR ISLAMPUR JABBAR / 118222 ===")
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.csv') or f.endswith('.txt'):
            filepath = os.path.join(root, f)
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    for line_no, line in enumerate(file, 1):
                        row_str = line.upper()
                        for term in search_terms:
                            if term.upper() in row_str:
                                print(f"File: [{f}] | Line {line_no}: {line.strip()[:200]}")
                                break
            except Exception as e:
                pass

print("\n=== SEARCHING XLSX FILES FOR ISLAMPUR JABBAR / 118222 ===")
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
