import os, csv, openpyxl, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
search_terms = ["115765", "148269", "Arifwala", "5747", "18000", "18,000"]

print("=== SEARCHING FAST ENGINEERING MAR - 26.csv FOR PO 115765 / 18,000 ===")
mar_file = os.path.join(base_dir, "FAST ENGINEERING MAR - 26.csv")
try:
    with open(mar_file, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, r in enumerate(csv.reader(f)):
            row_str = " | ".join(r)
            for term in search_terms:
                if term.upper() in row_str.upper():
                    print(f"Row {idx}: {row_str}")
                    break
except Exception as e:
    print(f"Error reading MAR file: {e}")

print("\n=== SEARCHING ALL OTHER CSV/TXT FILES FOR PO 115765 / ARIFWALA ===")
for root, dirs, files in os.walk(base_dir):
    for f in files:
        if f.endswith('.csv') or f.endswith('.txt'):
            if f == "FAST ENGINEERING MAR - 26.csv":
                continue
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

print("\n=== SEARCHING XLSX FILES FOR PO 115765 / ARIFWALA ===")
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
