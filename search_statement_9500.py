import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

print("=== SEARCHING BANK STATEMENT FOR 9,500 ===")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    if "9500" in text or "9,500" in text:
        print(f"\nFound 9,500 on Page {page_idx}:")
        lines = text.split('\n')
        for line in lines:
            if "9500" in line.replace(",", ""):
                print(f"  Line: {line[:200]}")
