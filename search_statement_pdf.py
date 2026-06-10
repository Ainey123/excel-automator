import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

target_amounts = [
    ("FES-BAL-877", "132,069", "132069"),
    ("FES-BAL-1227", "119,657", "119657"),
    ("FES-BAL-1195", "23,425", "23425"),
    ("FES-BAL-1197", "44,979", "44979"),
    ("FES-BAL-1184", "231,621.70", "231621"),
    ("FES-BAL-1228", "122,366", "122366"),
    ("FES-BAL-1335", "227,251", "227251")
]

print("=== SEARCHING BANK STATEMENT PDF FOR THE TRANSACTIONS ===")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    for label, amt_fmt, amt_raw in target_amounts:
        if amt_raw in text or amt_fmt in text:
            # Print page number and a few lines around the match
            lines = text.split('\n')
            print(f"\nMatch for {label} (Amt: {amt_fmt}) on Page {page_idx}:")
            for line in lines:
                if amt_raw in line or amt_fmt in line:
                    print(f"  Line: {line}")
