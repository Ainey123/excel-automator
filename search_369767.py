import os, sys, pypdf, csv, openpyxl

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING REGISTER FOR 369767 / 95,890 / 147614 ===")
po_register = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
try:
    with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, r in enumerate(csv.reader(f)):
            row_str = " | ".join(r)
            if "369767" in row_str or "95890" in row_str or "95,890" in row_str or "147614" in row_str or "146329" in row_str:
                print(f"Row {idx}: {row_str[:250]}")
except Exception as e:
    pass

print("\n=== SEARCHING Fast.xlsx FOR 369767 ===")
fast_xlsx = os.path.join(base_dir, "Fast.xlsx")
try:
    wb = openpyxl.load_workbook(fast_xlsx, read_only=True, data_only=True)
    for sheetname in wb.sheetnames:
        sheet = wb[sheetname]
        for r_idx, row in enumerate(sheet.iter_rows(values_only=True), 1):
            row_str = " | ".join([str(cell) for cell in row if cell is not None]).upper()
            if "369767" in row_str or "95890" in row_str:
                print(f"Fast.xlsx Sheet: [{sheetname}] | Row {r_idx}: {row_str[:250]}")
except Exception as e:
    pass

print("\n=== SEARCHING BANK STATEMENT FOR 95,890 ===")
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")
try:
    reader = pypdf.PdfReader(pdf_path)
    for page_idx, page in enumerate(reader.pages, 1):
        text = page.extract_text()
        if "95890" in text or "95,890" in text:
            print(f"\nFound match on Page {page_idx}:")
            lines = text.split('\n')
            for line in lines:
                if "95890" in line.replace(",", ""):
                    print(f"  Line: {line[:200]}")
except Exception as e:
    pass

print("Search complete.")
