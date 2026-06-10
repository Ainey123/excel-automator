import os, sys, pypdf, csv

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING REGISTER FOR FES-BAL-1304 ===")
po_register = os.path.join(base_dir, "COMPLETE_PAYMENT_STATUS_JAN_TO_MAR_2026.csv")
try:
    with open(po_register, 'r', encoding='utf-8', errors='ignore') as f:
        for idx, r in enumerate(csv.reader(f)):
            row_str = " | ".join(r)
            if "1304" in row_str or "115765" in row_str:
                print(f"Row {idx}: {row_str[:250]}")
except Exception as e:
    pass

print("\n=== SEARCHING BANK STATEMENT FOR 18,000 / FES-BAL-1304 ===")
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    if "18000" in text or "18,000" in text or "1304" in text:
        print(f"\nFound match on Page {page_idx}:")
        lines = text.split('\n')
        for line in lines:
            if "18000" in line.replace(",", "") or "1304" in line:
                print(f"  Line: {line[:200]}")
