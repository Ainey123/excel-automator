import os, csv, openpyxl, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"

print("=== SEARCHING BANK STATEMENT FOR AMOUNTS ===")
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")
reader = pypdf.PdfReader(pdf_path)

search_amounts = ["106233", "106,233", "339283", "339,283"]
for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    for amt in search_amounts:
        if amt in text:
            print(f"Found match on Page {page_idx}:")
            for line in text.split('\n'):
                if amt.replace(",", "") in line.replace(",", ""):
                    print(f"  Line: {line[:200]}")

print("\n=== SEARCHING CSV/TXT FILES FOR Y BLOCK / PO 114366 ===")
search_terms = ["114366", "Y Block", "106233", "106,233", "5502"]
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

print("Search complete.")
