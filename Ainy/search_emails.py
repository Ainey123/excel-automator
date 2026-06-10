import os, csv, openpyxl, re, sys

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING ALL FILES FOR EMAIL ADDRESSES ===")
email_pattern = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")

emails_found = {}

for root, dirs, files in os.walk(base_dir):
    for f in files:
        filepath = os.path.join(root, f)
        if f.endswith('.xlsx'):
            try:
                wb = openpyxl.load_workbook(filepath, read_only=True, data_only=True)
                for sheetname in wb.sheetnames:
                    sheet = wb[sheetname]
                    for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
                        row_str = " | ".join([str(cell) for cell in row if cell is not None])
                        matches = email_pattern.findall(row_str)
                        for m in matches:
                            if m not in emails_found:
                                emails_found[m] = f"Excel: [{f}] | Row {r_idx}"
            except Exception as e:
                pass
        elif f.endswith('.csv') or f.endswith('.txt'):
            try:
                with open(filepath, 'r', encoding='utf-8', errors='ignore') as file:
                    for line_no, line in enumerate(file, 1):
                        matches = email_pattern.findall(line)
                        for m in matches:
                            if m not in emails_found:
                                emails_found[m] = f"Text: [{f}] | Line {line_no}"
            except Exception as e:
                pass

for email, loc in emails_found.items():
    print(f"Email: {email:<40} | Found in: {loc}")

print("Search complete.")
