import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING REGISTER AND STATEMENT FOR PO 116357 / 89,000 ===")

# Search conventional register first
po_register = os.path.join(base_dir, "fast enigneering - pament register_files.csv")
with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
    import csv
    for idx, r in enumerate(csv.reader(f)):
        row_str = " | ".join(r)
        if "116357" in row_str or "89000" in row_str or "89,000" in row_str:
            print(f"Register Match Row {idx}: {row_str[:250]}")

# Search bank statement PDF
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")
reader = pypdf.PdfReader(pdf_path)
for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    if "89000" in text or "89,000" in text or "116357" in text:
        print(f"PDF Statement Match Page {page_idx}:")
        for line in text.split('\n'):
            if "89000" in line.replace(",", "") or "116357" in line:
                print(f"  Line: {line[:200]}")
