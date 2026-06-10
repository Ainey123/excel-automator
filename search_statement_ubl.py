import os, sys, pypdf

if sys.platform.startswith('win'):
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

base_dir = r"C:\Users\SL LAPTOP\Desktop\Ainy"
pdf_path = os.path.join(base_dir, "00761007345220_05192026103014.pdf")

search_numbers = ["313221", "313,221", "361036", "361,036", "202637526007", "11240"]

print("=== SEARCHING BANK STATEMENT PDF FOR UBL TRANSACTION ===")
reader = pypdf.PdfReader(pdf_path)

for page_idx, page in enumerate(reader.pages, 1):
    text = page.extract_text()
    for num in search_numbers:
        if num in text or num.replace(",", "") in text.replace(",", ""):
            print(f"\nFound {num} on Page {page_idx}!")
            lines = text.split('\n')
            for line in lines:
                if num in line or num.replace(",", "") in line.replace(",", ""):
                    print(f"  Line: {line}")
            break
